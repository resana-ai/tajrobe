"""Disputes, reports, blocks, and the staff desk that decides them and records bank transfers."""

import uuid
from datetime import UTC, datetime
from typing import Any, Literal

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.events.outbox import notify
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.models.dispute import DisputeRecord
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.payout import PayoutRecord
from tajrobe_api.models.safety import RefundRecord, SafetyReport, UserBlock
from tajrobe_api.services.ledger_service import LedgerService
from tajrobe_api.services.moderation_service import ModerationService
from tajrobe_api.services.session_service import SessionService


class SafetyService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def dispute(
        self, booking: SessionBooking, user_id: str, reason: str, details: str
    ) -> DisputeRecord:
        await self.db.refresh(booking, with_for_update=True)
        now = datetime.now(UTC)
        open_until = booking.dispute_deadline_at
        if (
            booking.status not in ("completed", "mentee_no_show", "mentor_no_show")
            or booking.escrow_released_at is not None
            or open_until is None
            or open_until <= now
        ):
            raise Problem(
                409, "dispute_closed", "A dispute can be opened for 24 hours after a session"
            )
        record = DisputeRecord(
            id=uuid.uuid4(),
            booking_id=booking.id,
            initiator_id=user_id,
            reason=reason,
            details=ModerationService.sanitize_text(details),
            status="pending_review",
        )
        self.db.add(record)
        booking.status, booking.dispute_deadline_at = "disputed", None  # settlement stops here
        await self.db.commit()
        return record

    async def decide_dispute(
        self, id_: uuid.UUID, staff_id: str, refund_percent: int, notes: str
    ) -> DisputeRecord:
        record = await self.db.get(DisputeRecord, id_, with_for_update=True)
        if record is None:
            raise not_found("Dispute")
        if record.status != "pending_review":
            raise Problem(409, "already_decided", "This dispute was already decided")
        booking = await self.db.get(SessionBooking, record.booking_id, with_for_update=True)
        assert booking is not None
        now = datetime.now(UTC)
        record.status = "resolved"
        record.resolution_notes, record.resolved_at = f"{staff_id}: {notes}", now
        await SessionService(self.db).settle_one(booking, now, refund_percent)
        mentor = await self.db.get(MentorProfile, booking.mentor_id)
        for person in {booking.mentee_id, mentor.user_id if mentor else booking.mentee_id}:
            notify(
                self.db,
                person,
                "dispute_decided",
                title=("اعتراض بررسی شد", "A dispute was decided"),
                body=("نتیجه را در صفحهٔ جلسه ببینید.", "See the outcome on the session page."),
                path=f"/sessions/{booking.id}",
            )
        await self.db.commit()
        return record

    async def report(
        self,
        reporter_id: str,
        *,
        booking: SessionBooking | None,
        mentor_id: uuid.UUID | None,
        reason: str,
        details: str,
        block: bool,
    ) -> SafetyReport:
        """About the other person in a session, or about a mentor's public profile."""
        mentor = await self.db.get(MentorProfile, booking.mentor_id if booking else mentor_id)
        if mentor is None:
            raise not_found("Mentor")
        reported = mentor.user_id
        if booking is not None and reporter_id == mentor.user_id:
            reported = booking.mentee_id
        if reported == reporter_id:
            raise Problem(409, "own_profile", "You cannot report yourself")
        record = SafetyReport(
            id=uuid.uuid4(),
            reporter_id=reporter_id,
            reported_user_id=reported,
            booking_id=booking.id if booking else None,
            reason=reason,
            details=details,
            status="open",
        )
        self.db.add(record)
        if block:
            await self.db.execute(
                insert(UserBlock)
                .values(blocker_id=reporter_id, blocked_id=reported)
                .on_conflict_do_nothing()
            )
        await self.db.commit()
        return record

    async def blocked_by_me(self, user_id: str, mentor_id: uuid.UUID) -> bool:
        """Expose only an outgoing block, never the mentor's choices or other users' reports."""
        row = await self.db.scalar(
            select(UserBlock.blocker_id)
            .join(MentorProfile, MentorProfile.user_id == UserBlock.blocked_id)
            .where(MentorProfile.id == mentor_id, UserBlock.blocker_id == user_id)
        )
        return row is not None

    async def unblock(self, user_id: str, mentor_id: uuid.UUID) -> None:
        mentor = await self.db.get(MentorProfile, mentor_id)
        if mentor is None:
            raise not_found("Mentor")
        await self.db.execute(
            delete(UserBlock).where(
                UserBlock.blocker_id == user_id, UserBlock.blocked_id == mentor.user_id
            )
        )
        await self.db.commit()

    # staff

    async def decide_report(
        self, id_: uuid.UUID, staff_id: str, notes: str, suspend_mentor: bool
    ) -> SafetyReport:
        record = await self.db.get(SafetyReport, id_, with_for_update=True)
        if record is None:
            raise not_found("Report")
        if record.status != "open":
            raise Problem(409, "already_decided", "This report was already decided")
        record.status, record.resolution_notes = "resolved", notes
        record.resolved_by, record.resolved_at = staff_id, datetime.now(UTC)
        if suspend_mentor:
            mentor = await self.db.scalar(
                select(MentorProfile).where(MentorProfile.user_id == record.reported_user_id)
            )
            if mentor is None:
                raise Problem(409, "not_a_mentor", "The reported person is not a mentor")
            mentor.is_active = False
        await self.db.commit()
        return record

    async def queue(
        self,
        kind: Literal["disputes", "reports", "payouts", "refunds"],
        done: bool,
        offset: int = 0,
    ) -> list[DisputeRecord] | list[SafetyReport] | list[PayoutRecord] | list[RefundRecord]:
        model: Any
        model, waiting = {
            "disputes": (DisputeRecord, "pending_review"),
            "reports": (SafetyReport, "open"),
            "payouts": (PayoutRecord, "pending"),
            "refunds": (RefundRecord, "pending"),
        }[kind]
        match = model.status != waiting if done else model.status == waiting
        rows = await self.db.scalars(
            select(model)
            .where(match)
            .order_by(model.created_at.desc(), model.id)
            .limit(200)
            .offset(offset)
        )
        return list(rows.all())

    async def record_transfer(
        self, kind: Literal["payouts", "refunds"], id_: uuid.UUID, transfer_ref: str
    ) -> PayoutRecord | RefundRecord:
        """Staff sent the money at the bank and enter its reference. Tajrobe moves no money itself."""
        record: PayoutRecord | RefundRecord | None
        if kind == "payouts":
            record = await self.db.get(PayoutRecord, id_, with_for_update=True)
        else:
            record = await self.db.get(RefundRecord, id_, with_for_update=True)
        if record is None:
            raise not_found("Record")
        if record.status != "pending":
            raise Problem(409, "already_decided", "This transfer was already recorded")
        if isinstance(record, PayoutRecord):
            mentor = await self.db.get(MentorProfile, record.mentor_id)
            record.sheba_number = record.sheba_number or (mentor.sheba_payee_id if mentor else None)
            if not record.sheba_number:
                raise Problem(409, "sheba_missing", "The mentor has not given a bank account yet")
            amount, party, name = record.net_amount_toman, "mentor", "payout"
            person = mentor.user_id if mentor else None
        else:
            amount, party, name = record.amount_toman + record.goodwill_toman, "mentee", "refund"
            person = record.user_id
        record.status, record.transfer_ref = "processed", transfer_ref
        record.processed_at = datetime.now(UTC)
        await LedgerService(self.db).record_entry(
            ref_type=record.ref_type,
            ref_id=record.ref_id,
            kind=name,
            amount_toman=amount,
            party=party,
            billing_ref=transfer_ref,
            idempotency_key=f"{name}_{record.id}",
        )
        if person:
            sent = ("پول فرستاده شد", "The money was sent")
            notify(
                self.db,
                person,
                f"{name}_sent",
                title=sent,
                body=(f"شمارهٔ پیگیری: {transfer_ref}", f"Bank reference: {transfer_ref}"),
                path="/earnings" if name == "payout" else "/sessions",
            )
        await self.db.commit()
        return record
