"""SessionBooking SQLAlchemy model."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from tajrobe_api.database import Base


class SessionBooking(Base):
    __tablename__ = "session_bookings"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    booking_code: Mapped[str] = mapped_column(String(16), unique=True, index=True, nullable=False)
    offering_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("offerings.id"), nullable=False)
    mentor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("mentor_profiles.id"), nullable=False, index=True
    )
    mentee_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    mentee_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    start_time_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), index=True, nullable=False
    )
    end_time_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    price_toman_snapshotted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cancellation_policy: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(25), default="confirmed", nullable=False, index=True)
    # the mentor's own room, copied when the session is confirmed; empty until the mentor adds one
    meeting_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    pre_session_goal: Mapped[str] = mapped_column(Text, nullable=False)
    intake_answers: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    pre_session_files: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    # the workspace that pays, the payment Core opened for it, and when an unpaid slot is freed
    org_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    payment_id: Mapped[str | None] = mapped_column(
        String(64), unique=True, index=True, nullable=True
    )
    payment_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    payment_due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    escrow_held: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    escrow_released_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    dispute_deadline_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    has_connection_rescheduled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reschedule_proposals: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    # "day" and "hour" once sent; empty again when the session moves
    reminders_sent: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    # what the mentee wrote for the mentor to read first: situation and questions
    preparation: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    cancellation_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    refund_amount_toman: Mapped[int | None] = mapped_column(Integer, nullable=True)
    goodwill_credit_toman: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cancelled_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
