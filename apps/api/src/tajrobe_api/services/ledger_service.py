"""Double-entry ledger service managing immutable financial mutations."""

from __future__ import annotations

import uuid
from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.models.ledger import LedgerEntry


class LedgerService:
    """Service to record immutable, idempotent double-entry ledger records."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_idempotency_key(self, idempotency_key: str) -> LedgerEntry | None:
        """Fetch existing ledger entry by idempotency key."""
        stmt = select(LedgerEntry).where(LedgerEntry.idempotency_key == idempotency_key)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def record_entry(
        self,
        ref_type: str,
        ref_id: uuid.UUID,
        kind: str,
        amount_toman: int,
        party: str,
        idempotency_key: str,
        billing_ref: str | None = None,
    ) -> LedgerEntry:
        """Record an immutable, idempotent ledger entry."""
        existing = await self.get_by_idempotency_key(idempotency_key)
        if existing:
            return existing

        entry = LedgerEntry(
            ref_type=ref_type,
            ref_id=ref_id,
            kind=kind,
            amount_toman=amount_toman,
            party=party,
            billing_ref=billing_ref,
            idempotency_key=idempotency_key,
            created_at=datetime.now(UTC),
        )
        self.session.add(entry)
        await self.session.flush()
        return entry

    async def record_charge_and_hold(
        self,
        ref_type: str,
        ref_id: uuid.UUID,
        amount_toman: int,
        billing_ref: str | None = None,
        idempotency_prefix: str | None = None,
    ) -> tuple[LedgerEntry, LedgerEntry]:
        """Record initial payment charge (mentee debit) and escrow hold (platform hold)."""
        prefix = idempotency_prefix or f"{ref_type}_{ref_id}_charge_hold"

        charge_entry = await self.record_entry(
            ref_type=ref_type,
            ref_id=ref_id,
            kind="charge",
            amount_toman=amount_toman,
            party="mentee",
            billing_ref=billing_ref,
            idempotency_key=f"{prefix}_charge",
        )

        hold_entry = await self.record_entry(
            ref_type=ref_type,
            ref_id=ref_id,
            kind="hold",
            amount_toman=amount_toman,
            party="platform",
            billing_ref=billing_ref,
            idempotency_key=f"{prefix}_hold",
        )

        return charge_entry, hold_entry

    async def record_release_and_commission(
        self,
        ref_type: str,
        ref_id: uuid.UUID,
        gross_amount_toman: int,
        commission_amount_toman: int,
        net_amount_toman: int,
        billing_ref: str | None = None,
        idempotency_prefix: str | None = None,
    ) -> tuple[LedgerEntry, LedgerEntry]:
        """Record payout release to mentor and platform commission deduction."""
        prefix = idempotency_prefix or f"{ref_type}_{ref_id}_settle"

        release_entry = await self.record_entry(
            ref_type=ref_type,
            ref_id=ref_id,
            kind="release",
            amount_toman=net_amount_toman,
            party="mentor",
            billing_ref=billing_ref,
            idempotency_key=f"{prefix}_release",
        )

        commission_entry = await self.record_entry(
            ref_type=ref_type,
            ref_id=ref_id,
            kind="commission",
            amount_toman=commission_amount_toman,
            party="platform",
            billing_ref=billing_ref,
            idempotency_key=f"{prefix}_commission",
        )

        return release_entry, commission_entry

    async def record_refund(
        self,
        ref_type: str,
        ref_id: uuid.UUID,
        refund_amount_toman: int,
        party: str = "mentee",
        billing_ref: str | None = None,
        idempotency_key: str | None = None,
    ) -> LedgerEntry:
        """Record money owed back. ``refund`` is written only when staff confirm the transfer."""
        key = idempotency_key or f"{ref_type}_{ref_id}_refund_{refund_amount_toman}"
        return await self.record_entry(
            ref_type=ref_type,
            ref_id=ref_id,
            kind="refund_due",
            amount_toman=refund_amount_toman,
            party=party,
            billing_ref=billing_ref,
            idempotency_key=key,
        )

    async def get_entries_for_ref(self, ref_type: str, ref_id: uuid.UUID) -> Sequence[LedgerEntry]:
        """Retrieve all ledger entries associated with a reference ID."""
        stmt = (
            select(LedgerEntry)
            .where(LedgerEntry.ref_type == ref_type, LedgerEntry.ref_id == ref_id)
            .order_by(LedgerEntry.created_at.asc())
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()
