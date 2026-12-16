"""OfficeHour SQLAlchemy model for Group Mentoring and Office Hours (US9)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from tajrobe_api.database import Base


class OfficeHour(Base):
    __tablename__ = "office_hours"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    mentor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("mentor_profiles.id"), nullable=False, index=True
    )
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    start_time_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    end_time_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    booked_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    price_per_seat_toman: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(25), default="scheduled", nullable=False, index=True)
    meeting_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    question_queue: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    reminders_sent: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )


class OfficeHourSeat(Base):
    """One person's place in a group session. A paid place waits for its payment."""

    __tablename__ = "office_hour_seats"
    __table_args__ = (UniqueConstraint("office_hour_id", "user_id"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    office_hour_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("office_hours.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        String(25), default="registered", nullable=False
    )  # awaiting_payment, registered, expired, cancelled
    price_toman: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    org_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    payment_id: Mapped[str | None] = mapped_column(
        String(64), unique=True, index=True, nullable=True
    )
    payment_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    payment_due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
    settled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
