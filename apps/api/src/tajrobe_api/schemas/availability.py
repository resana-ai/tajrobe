"""Pydantic schemas for Mentor Availability schedule rules, exceptions, and calendar subscription."""

from __future__ import annotations

import datetime
import uuid

from pydantic import BaseModel, Field


class AvailabilityRuleItem(BaseModel):
    # Day of week: 0=Saturday (Shanbeh), 1=Sunday, 2=Monday, 3=Tuesday, 4=Wednesday, 5=Thursday, 6=Friday (Jomeh)
    day_of_week: int = Field(..., ge=0, le=6, description="0=Saturday..6=Friday")
    start_time_local: str = Field(
        ..., pattern=r"^([01]\d|2[0-3]):[0-5]\d$", description="Local start time (HH:MM)"
    )
    end_time_local: str = Field(
        ..., pattern=r"^([01]\d|2[0-3]):[0-5]\d$", description="Local end time (HH:MM)"
    )
    buffer_minutes: int = Field(default=15, ge=0, le=60)
    daily_max_sessions: int = Field(default=4, ge=1, le=12)

    model_config = {"from_attributes": True}


class AvailabilityExceptionItem(BaseModel):
    exception_date: datetime.date
    is_available: bool = False
    start_time_local: str | None = Field(default=None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    end_time_local: str | None = Field(default=None, pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    reason: str | None = Field(default=None, max_length=150)

    model_config = {"from_attributes": True}


class UpdateAvailabilityRequest(BaseModel):
    rules: list[AvailabilityRuleItem] = Field(max_length=42)
    exceptions: list[AvailabilityExceptionItem] = Field(default_factory=list, max_length=200)


class MentorAvailabilityResponse(BaseModel):
    mentor_id: uuid.UUID
    timezone: str
    calendar_feed_url: str | None = None  # none until the server has a feed secret
    rules: list[AvailabilityRuleItem]
    exceptions: list[AvailabilityExceptionItem]
