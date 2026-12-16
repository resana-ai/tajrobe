"""PayoutRecord SQLAlchemy model for marketplace escrow settlements."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from tajrobe_api.database import Base


def utc_now() -> datetime:
    """Return timezone-aware current UTC time."""
    return datetime.now(UTC)


class PayoutRecord(Base):
    __tablename__ = "payout_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    mentor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("mentor_profiles.id", ondelete="CASCADE"), index=True, nullable=False
    )
    ref_type: Mapped[str] = mapped_column(String(30), nullable=False)  # booking, question, seat
    ref_id: Mapped[uuid.UUID] = mapped_column(Uuid, unique=True, index=True, nullable=False)
    gross_amount_toman: Mapped[int] = mapped_column(Integer, nullable=False)
    commission_amount_toman: Mapped[int] = mapped_column(Integer, nullable=False)
    net_amount_toman: Mapped[int] = mapped_column(Integer, nullable=False)
    # empty until the mentor gives one; staff cannot pay the record out before that
    sheba_number: Mapped[str | None] = mapped_column(String(34), nullable=True)
    transfer_ref: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(
        String(25), default="pending", nullable=False
    )  # pending until staff record the bank transfer, then processed
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
