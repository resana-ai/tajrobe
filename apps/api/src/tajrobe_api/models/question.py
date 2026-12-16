"""QuestionThread SQLAlchemy model for asynchronous text and voice Q&A (72h SLA)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from tajrobe_api.database import Base


class QuestionThread(Base):
    __tablename__ = "question_threads"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    offering_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("offerings.id"), nullable=False)
    mentor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("mentor_profiles.id"), nullable=False, index=True
    )
    mentee_id: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    mentee_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    question_audio_file_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    question_transcript: Mapped[str | None] = mapped_column(Text, nullable=True)
    transcript_tries: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    transcript_lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    price_toman: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    org_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    payment_id: Mapped[str | None] = mapped_column(
        String(64), unique=True, index=True, nullable=True
    )
    payment_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    payment_due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # awaiting_payment, pending, answered, declined, expired
    status: Mapped[str] = mapped_column(String(25), default="pending", index=True, nullable=False)
    # deadline_at_utc: exactly 72 hours from created_at
    deadline_at_utc: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), index=True, nullable=False
    )
    answer_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    answer_audio_file_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    answered_at_utc: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decline_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    closed_at_utc: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )
