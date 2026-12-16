"""Mentors a person keeps to come back to. Only that person sees the list."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from tajrobe_api.database import Base


class FavouriteMentor(Base):
    __tablename__ = "favourite_mentors"

    user_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    mentor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("mentor_profiles.id", ondelete="CASCADE"), primary_key=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
