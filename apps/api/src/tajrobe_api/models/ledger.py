"""LedgerEntry model for double-entry marketplace escrow accounting."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from tajrobe_api.database import Base


def utc_now() -> datetime:
    """Return timezone-aware current UTC datetime."""
    return datetime.now(UTC)


class LedgerEntry(Base):
    """Immutable ledger record representing double-entry financial mutations."""

    __tablename__ = "ledger_entries"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    ref_type: Mapped[str] = mapped_column(
        String(30), nullable=False, index=True
    )  # 'booking', 'seat', 'question'
    ref_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False, index=True)
    kind: Mapped[str] = mapped_column(
        String(30), nullable=False, index=True
    )  # 'charge', 'hold', 'release', 'commission', 'refund', 'payout', 'adjustment'
    amount_toman: Mapped[int] = mapped_column(Integer, nullable=False)
    party: Mapped[str] = mapped_column(String(20), nullable=False)  # 'mentee', 'mentor', 'platform'
    billing_ref: Mapped[str | None] = mapped_column(String(100), nullable=True)
    idempotency_key: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False, index=True
    )
