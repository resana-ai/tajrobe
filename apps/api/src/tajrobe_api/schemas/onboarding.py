"""Pydantic schemas for Mentor Onboarding, Profile Settings, and Offerings."""

from __future__ import annotations

import re
import uuid
from datetime import datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import AfterValidator, BaseModel, Field
from tajrobe_api.schemas.mentor import OfferingItem
from tajrobe_api.services.moderation_service import to_ascii_digits
from tajrobe_api.services.rooms import MeetingLink, automatic


def _sheba(value: str) -> str:
    """An Iranian bank account number (IR + 24 digits) whose check digits are right."""
    text = to_ascii_digits(value).replace(" ", "").upper()
    if not re.fullmatch(r"IR\d{24}", text) or int(text[4:] + "1827" + text[2:4]) % 97 != 1:
        raise ValueError("not a valid Sheba number")
    return text


def _zone(value: str) -> str:
    try:
        ZoneInfo(value)
    except (KeyError, ValueError, OSError) as exc:
        raise ValueError("unknown time zone") from exc
    return value


Sheba = Annotated[str, AfterValidator(_sheba)]
Zone = Annotated[str, AfterValidator(_zone)]


class MentorApplyRequest(BaseModel):
    display_name: str = Field(..., min_length=2, max_length=100)
    headline: str = Field(..., min_length=5, max_length=200)
    bio: str = Field(..., min_length=10)
    years_experience: int = Field(default=0, ge=0)
    industry: str = Field(..., min_length=2, max_length=100)
    company_display_mode: str = Field(default="named", pattern="^(named|industry_only|hidden)$")
    company_name: str | None = Field(default=None, max_length=100)
    timezone: Zone = "Asia/Tehran"
    skills: list[str] = Field(default_factory=list)
    sheba_payee_id: Sheba | None = None
    meeting_url: MeetingLink | None = Field(default=None, max_length=500)


class MentorProfileUpdateRequest(BaseModel):
    display_name: str | None = Field(default=None, min_length=2, max_length=100)
    headline: str | None = Field(default=None, min_length=5, max_length=200)
    bio: str | None = Field(default=None, min_length=10)
    years_experience: int | None = Field(default=None, ge=0)
    industry: str | None = Field(default=None, min_length=2, max_length=100)
    company_display_mode: str | None = Field(default=None, pattern="^(named|industry_only|hidden)$")
    company_name: str | None = Field(default=None, max_length=100)
    vacation_mode: bool | None = None
    vacation_return_date: datetime | None = None
    sheba_payee_id: Sheba | None = None
    meeting_url: MeetingLink | None = Field(default=None, max_length=500)
    skills: list[str] | None = None
    timezone: Zone | None = None


class VerifyEmailRequest(BaseModel):
    corporate_email: str = Field(
        ..., description="Corporate/work email address to verify affiliation"
    )


class ConfirmEmailRequest(BaseModel):
    corporate_email: str
    otp: str = Field(..., min_length=4, max_length=10, description="Verification code received")


class VerifyEmailResponse(BaseModel):
    status: str
    domain: str


class ConfirmEmailResponse(BaseModel):
    verified: bool
    domain: str


class OfferingCreateRequest(BaseModel):
    offering_type: str = Field(
        default="session_1on1", pattern="^(session_1on1|office_hour|short_question)$"
    )
    title: str = Field(..., min_length=3, max_length=150)
    description: str = Field(..., min_length=5)
    duration_minutes: int = Field(default=45)
    price_toman: int = Field(default=0, ge=0)
    is_free: bool = False
    language: str = Field(default="fa", pattern="^(fa|en|both)$")
    intake_questions: list[str] = Field(default_factory=list, max_length=5)


class OfferingUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = Field(default=None, min_length=5)
    duration_minutes: int | None = None
    price_toman: int | None = Field(default=None, ge=0)
    is_free: bool | None = None
    language: str | None = Field(default=None, pattern="^(fa|en|both)$")
    intake_questions: list[str] | None = Field(default=None, max_length=5)
    is_active: bool | None = None


class MentorSelfResponse(BaseModel):
    id: uuid.UUID
    user_id: str
    display_name: str
    headline: str
    bio: str
    years_experience: int
    industry: str
    company_display_mode: str
    company_name: str | None = None
    company_display: str
    verified_work_email: bool
    work_email_domain: str | None = None
    total_sessions_completed: int
    timezone: str
    vacation_mode: bool
    vacation_return_date: datetime | None = None
    sheba_payee_id: str | None = None
    meeting_url: str | None = None
    automatic_room: bool = Field(default_factory=automatic)
    skills: list[str] = Field(default_factory=list)
    is_active: bool
    offerings: list[OfferingItem] = Field(default_factory=list)

    model_config = {"from_attributes": True}
