"""Pydantic schemas for Mentor Discovery and Profiles."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class OfferingItem(BaseModel):
    id: uuid.UUID
    offering_type: str = "session_1on1"
    title: str
    description: str
    duration_minutes: int
    price_toman: int
    is_free: bool
    language: str = "fa"
    intake_questions: list[str] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class MentorSummary(BaseModel):
    id: uuid.UUID
    display_name: str
    headline: str
    company_display: str
    rating: float | None = None  # the plain average of the published reviews; None without any
    reviews_count: int = 0
    total_sessions: int
    starting_price_toman: int
    years_experience: int = 0
    nearest_slot_utc: str | None = None
    is_new: bool = False
    skills: list[str] = Field(default_factory=list)
    verified_work_email: bool = False

    model_config = {"from_attributes": True}


class MentorListResponse(BaseModel):
    items: list[MentorSummary]
    total: int
    next_cursor: str | None = None


class MentorDetailResponse(BaseModel):
    id: uuid.UUID
    display_name: str
    headline: str
    bio: str
    industry: str
    company_display: str
    verified_work_email: bool
    rating: float | None = None
    reviews_count: int = 0
    total_sessions: int
    timezone: str
    skills: list[str] = Field(default_factory=list)
    offerings: list[OfferingItem] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class TimeSlot(BaseModel):
    start_utc: str
    end_utc: str
    start_local_formatted: str
    jalali_date: str


class AvailabilitySlotsResponse(BaseModel):
    mentor_id: uuid.UUID
    timezone: str
    slots: list[TimeSlot]


class PublicReview(BaseModel):
    """A review as visitors see it, without who wrote it."""

    id: uuid.UUID
    rating: int
    review_text: str
    created_at: datetime

    model_config = {"from_attributes": True}


class GuidedMatchRequest(BaseModel):
    role_or_goal: str = Field(min_length=2, max_length=300)
    skill: str | None = Field(default=None, max_length=100)
    max_budget_toman: int | None = None
    language: str | None = "fa"


class MatchReason(BaseModel):
    """``code`` is skill, role, verified, rating, budget or next_time; the web app words it."""

    code: str
    value: str


class GuidedMentorMatch(BaseModel):
    mentor: MentorSummary
    match_score: float
    match_reasons: list[MatchReason]
    explanation: str | None = None  # one AI sentence, for signed-in people only


class GuidedMatchResponse(BaseModel):
    matches: list[GuidedMentorMatch]
    found: int = 0  # how many fit; the best five are in ``matches``
