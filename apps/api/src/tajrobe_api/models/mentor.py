"""MentorProfile SQLAlchemy model."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    Index,
    Integer,
    String,
    Text,
    Uuid,
    event,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship
from tajrobe_api.database import Base
from tajrobe_api.services.text_normalizer import index_words

if TYPE_CHECKING:
    from tajrobe_api.models.availability import AvailabilityException, AvailabilityRule
    from tajrobe_api.models.offering import Offering


class MentorProfile(Base):
    __tablename__ = "mentor_profiles"
    __table_args__ = (
        Index(
            "ix_mentor_profiles_search",
            text("array_to_tsvector(search_words)"),
            postgresql_using="gin",
        ),
        Index(
            "ix_mentor_profiles_skills",
            text("array_to_tsvector(skill_words)"),
            postgresql_using="gin",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    headline: Mapped[str] = mapped_column(String(200), nullable=False)
    bio: Mapped[str] = mapped_column(Text, nullable=False)
    years_experience: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    industry: Mapped[str] = mapped_column(String(100), nullable=False)
    company_display_mode: Mapped[str] = mapped_column(String(20), default="named", nullable=False)
    company_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    verified_work_email: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    work_email_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    work_email_domain: Mapped[str | None] = mapped_column(String(100), nullable=True)
    rating_bayesian: Mapped[float] = mapped_column(Float, default=5.00, nullable=False)
    total_sessions_completed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="Asia/Tehran", nullable=False)
    vacation_mode: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    vacation_return_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    meeting_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    cancelled_sessions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    sheba_payee_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    skills: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    # what people find the profile by, in one spelling; written with the profile, see below
    search_words: Mapped[list[str]] = mapped_column(
        ARRAY(Text), default=list, server_default="{}", nullable=False
    )
    skill_words: Mapped[list[str]] = mapped_column(
        ARRAY(Text), default=list, server_default="{}", nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    offerings: Mapped[list[Offering]] = relationship(
        "Offering", back_populates="mentor", cascade="all, delete-orphan"
    )
    availability_rules: Mapped[list[AvailabilityRule]] = relationship(
        "AvailabilityRule", back_populates="mentor", cascade="all, delete-orphan"
    )
    availability_exceptions: Mapped[list[AvailabilityException]] = relationship(
        "AvailabilityException", back_populates="mentor", cascade="all, delete-orphan"
    )

    @property
    def company_display(self) -> str:
        if self.company_display_mode == "named" and self.company_name:
            return self.company_name
        elif self.company_display_mode == "industry_only":
            return self.industry
        return ""


@event.listens_for(MentorProfile, "before_insert")
@event.listens_for(MentorProfile, "before_update")
def _write_search_words(_mapper: object, _connection: object, mentor: MentorProfile) -> None:
    mentor.skill_words = index_words(*(mentor.skills or []))
    mentor.search_words = sorted(
        {
            *mentor.skill_words,
            *index_words(
                mentor.display_name,
                mentor.headline,
                mentor.bio,
                mentor.industry,
                mentor.company_display,
            ),
        }
    )
