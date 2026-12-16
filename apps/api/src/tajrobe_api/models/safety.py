"""Reports, blocks, pending refunds, work-email codes and account deletions."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from tajrobe_api.database import Base


def _now() -> datetime:
    return datetime.now(UTC)


class SafetyReport(Base):
    __tablename__ = "safety_reports"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    reporter_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    reported_user_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    booking_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("session_bookings.id", ondelete="SET NULL"), nullable=True
    )
    reason: Mapped[str] = mapped_column(String(100), nullable=False)
    details: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="open", index=True, nullable=False)
    resolution_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolved_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, nullable=False
    )


class UserBlock(Base):
    """Neither side of a block can book or ask the other."""

    __tablename__ = "user_blocks"

    blocker_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    blocked_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, nullable=False
    )


class RefundRecord(Base):
    """Money owed back to a payer. Core has no refund call, so staff return it and record the reference."""

    __tablename__ = "refund_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    ref_type: Mapped[str] = mapped_column(String(30), nullable=False)
    ref_id: Mapped[uuid.UUID] = mapped_column(Uuid, index=True, nullable=False)
    user_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    org_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    payment_id: Mapped[str] = mapped_column(String(64), nullable=False)
    amount_toman: Mapped[int] = mapped_column(Integer, nullable=False)
    goodwill_toman: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True, nullable=False)
    transfer_ref: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, nullable=False
    )
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class WorkEmailCode(Base):
    __tablename__ = "work_email_codes"

    mentor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("mentor_profiles.id", ondelete="CASCADE"), primary_key=True
    )
    email_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    code_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class DeletionRequest(Base):
    """An account to erase as soon as no session, question or money of theirs is open."""

    __tablename__ = "deletion_requests"

    user_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    dsr_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # nothing is open any more, and deleting did not work: an alert reads this
    failed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    requested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_now, nullable=False
    )
