"""Money in and money owed. Core takes payments; it has no refund or payout call, so those are recorded
as pending until Resana staff transfer the money and enter the bank reference."""

import logging
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.config import settings
from tajrobe_api.errors import Problem
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.office_hour import OfficeHourSeat
from tajrobe_api.models.payout import PayoutRecord
from tajrobe_api.models.question import QuestionThread
from tajrobe_api.models.safety import RefundRecord
from tajrobe_api.services.core_client import CoreError, core_id, get_core_client
from tajrobe_api.services.ledger_service import LedgerService

log = logging.getLogger("tajrobe.payments")
type Payable = SessionBooking | QuestionThread | OfficeHourSeat
IRR_PER_TOMAN = 10


def price_of(item: Payable) -> int:
    return item.price_toman_snapshotted if isinstance(item, SessionBooking) else item.price_toman


def ref_of(item: Payable) -> str:
    if isinstance(item, SessionBooking):
        return "booking"
    return "question" if isinstance(item, QuestionThread) else "seat"


def payer_of(item: Payable) -> str:
    return item.user_id if isinstance(item, OfficeHourSeat) else item.mentee_id


async def open_checkout(item: Payable, *, org_id: str | None, path: str) -> None:
    """Ask Core for a payment page and keep its id on the item. The caller commits."""
    if not org_id:
        raise Problem(409, "workspace_required", "Choose the workspace that pays for this")
    kind = ref_of(item)
    checkout = await get_core_client().checkout(
        org_id=org_id,
        item=f"tajrobe.{kind}",
        amount_irr=price_of(item) * IRR_PER_TOMAN,
        return_url=f"{settings.public_url.rstrip('/')}{path}",
        key=f"tajrobe:{kind}:{item.id}",
    )
    item.org_id = org_id
    item.payment_id, item.payment_url = str(checkout["id"]), str(checkout["url"])
    item.payment_due_at = datetime.now(UTC) + timedelta(minutes=settings.payment_window_minutes)


async def refund(session: AsyncSession, item: Payable, amount: int, goodwill: int = 0) -> None:
    """Record what the payer is owed. Nothing is owed for something that was never paid."""
    if item.paid_at is None or item.payment_id is None or amount <= 0:
        return
    session.add(
        RefundRecord(
            ref_type=ref_of(item),
            ref_id=item.id,
            user_id=payer_of(item),
            org_id=item.org_id,
            payment_id=item.payment_id,
            amount_toman=amount,
            goodwill_toman=goodwill,
        )
    )
    await LedgerService(session).record_refund(
        ref_type=ref_of(item),
        ref_id=item.id,
        refund_amount_toman=amount,
        billing_ref=item.payment_id,
        idempotency_key=f"{ref_of(item)}_{item.id}_refund_due",
    )
    if goodwill:
        await LedgerService(session).record_entry(
            ref_type=ref_of(item),
            ref_id=item.id,
            kind="goodwill_due",
            amount_toman=goodwill,
            party="mentee",
            billing_ref=item.payment_id,
            idempotency_key=f"{ref_of(item)}_{item.id}_goodwill_due",
        )


async def owe_mentor(
    session: AsyncSession, item: Payable, mentor_id: uuid.UUID, gross: int
) -> PayoutRecord | None:
    """Record what the mentor is owed for a paid item, after Tajrobe's commission."""
    if item.paid_at is None or gross <= 0:
        return None
    fee = gross * settings.commission_percent // 100
    mentor = await session.get(MentorProfile, mentor_id)
    payout = PayoutRecord(
        mentor_id=mentor_id,
        ref_type=ref_of(item),
        ref_id=item.id,
        gross_amount_toman=gross,
        commission_amount_toman=fee,
        net_amount_toman=gross - fee,
        sheba_number=mentor.sheba_payee_id if mentor else None,
        status="pending",
    )
    session.add(payout)
    await LedgerService(session).record_release_and_commission(
        ref_type=ref_of(item),
        ref_id=item.id,
        gross_amount_toman=gross,
        commission_amount_toman=fee,
        net_amount_toman=gross - fee,
        billing_ref=item.payment_id,
        idempotency_prefix=f"{ref_of(item)}_{item.id}",
    )
    return payout


async def reconcile_booking(session: AsyncSession, booking: SessionBooking, payer: str) -> None:
    """Read the existing Core receipt. Never use redirect parameters as payment evidence."""
    from tajrobe_api.services.people import own_workspace

    if booking.mentee_id != payer:
        raise Problem(403, "not_your_booking", "Only the payer can check this receipt")
    if booking.paid_at is not None:
        return
    payment_id, org = booking.payment_id, booking.org_id
    if not org or not payment_id or booking.status not in {"awaiting_payment", "expired"}:
        raise Problem(409, "no_checkout", "There is no payment to reconcile")
    await session.commit()  # release the connection before checking membership and payment with Core
    try:
        await own_workspace(payer, org)
        receipt = await get_core_client().call("GET", f"/checkout-sessions/{core_id('payment_id', payment_id)}", org_id=org)
    except (CoreError, ValueError) as exc:
        raise Problem(503, "receipt_unavailable", "The receipt could not be verified") from exc
    await session.refresh(booking, with_for_update=True)
    if (booking.mentee_id, booking.org_id, booking.payment_id) != (payer, org, payment_id):
        raise Problem(409, "no_checkout", "The booking changed during verification")
    if booking.paid_at is not None:
        return  # an event or another check reached the ledger first
    invalid = Problem(502, "receipt_unavailable", "The payment receipt could not be matched")
    if (
        not isinstance(receipt, dict)
        or receipt.get("payment_id") != payment_id
        or receipt.get("org_id") != org
        or receipt.get("product") != "tajrobe"
        or receipt.get("item") != "tajrobe.booking"
        or type(receipt.get("amount_irr")) is not int
        or receipt["amount_irr"] != price_of(booking) * IRR_PER_TOMAN
        or receipt.get("status") not in ("paid", "pending", "cancelled", "failed")
    ):
        raise invalid
    if receipt["status"] == "paid":
        try:
            verified = datetime.fromisoformat(receipt["verified_at"])
        except (ValueError, TypeError, KeyError) as exc:
            raise invalid from exc
        if verified.tzinfo is None:
            raise invalid
        await invoice_paid(session, receipt, verified_at=verified)
    elif booking.status == "awaiting_payment" and (
        receipt["status"] in ("failed", "cancelled")
        or booking.payment_due_at is None
        or booking.payment_due_at <= datetime.now(UTC)
    ):
        booking.status = "expired"
    await session.commit()


async def invoice_paid(
    session: AsyncSession, data: dict[str, Any], *, verified_at: datetime | None = None
) -> None:
    """``core.invoice.paid``. The payment id must be one Tajrobe opened, for the same price and payer."""
    from tajrobe_api.services.booking_service import BookingService
    from tajrobe_api.services.office_hour_service import OfficeHourService
    from tajrobe_api.services.question_service import QuestionService

    if data.get("product") != "tajrobe" or not data.get("item"):
        return  # another product's payment, or a plan
    payment_id = str(data.get("payment_id") or "")
    item: Payable | None = None
    for model in (SessionBooking, QuestionThread, OfficeHourSeat):
        item = await session.scalar(
            select(model).where(model.payment_id == payment_id)
            .with_for_update().execution_options(populate_existing=True)
        )
        if item is not None:
            break
    if item is None:
        log.error("paid but unknown: payment=%s", payment_id)
        return
    if item.paid_at is not None:
        return
    if (
        type(data.get("amount_irr")) is not int
        or data["amount_irr"] != price_of(item) * IRR_PER_TOMAN
        or data.get("org_id") != item.org_id
        or data["item"] != f"tajrobe.{ref_of(item)}"
    ):
        log.error("paid with a different amount or workspace: payment=%s", payment_id)
        return
    item.paid_at = verified_at or datetime.now(UTC)
    await LedgerService(session).record_charge_and_hold(
        ref_type=ref_of(item),
        ref_id=item.id,
        amount_toman=price_of(item),
        billing_ref=payment_id,
        idempotency_prefix=f"{ref_of(item)}_{item.id}",
    )
    if isinstance(item, SessionBooking):
        await BookingService(session).paid(item)
    elif isinstance(item, QuestionThread):
        await QuestionService(session).paid(item)
    else:
        await OfficeHourService(session).paid(item)
