"""AvailabilityRule and AvailabilityException SQLAlchemy models."""

from __future__ import annotations

import datetime
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from tajrobe_api.database import Base

if TYPE_CHECKING:
    from tajrobe_api.models.mentor import MentorProfile


class AvailabilityRule(Base):
    __tablename__ = "availability_rules"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    mentor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("mentor_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Day of week: 0=Saturday (Shanbeh), 1=Sunday, 2=Monday, 3=Tuesday, 4=Wednesday, 5=Thursday, 6=Friday (Jomeh)
    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time_local: Mapped[str] = mapped_column(String(10), nullable=False)  # "HH:MM"
    end_time_local: Mapped[str] = mapped_column(String(10), nullable=False)  # "HH:MM"
    buffer_minutes: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    daily_max_sessions: Mapped[int] = mapped_column(Integer, default=4, nullable=False)

    mentor: Mapped[MentorProfile] = relationship(
        "MentorProfile", back_populates="availability_rules"
    )


class AvailabilityException(Base):
    __tablename__ = "availability_exceptions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    mentor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("mentor_profiles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    exception_date: Mapped[datetime.date] = mapped_column(Date, nullable=False, index=True)
    is_available: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    start_time_local: Mapped[str | None] = mapped_column(String(10), nullable=True)
    end_time_local: Mapped[str | None] = mapped_column(String(10), nullable=True)
    reason: Mapped[str | None] = mapped_column(String(150), nullable=True)

    mentor: Mapped[MentorProfile] = relationship(
        "MentorProfile", back_populates="availability_exceptions"
    )
