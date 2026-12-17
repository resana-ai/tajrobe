"""Holds, bookings and what each side of a session sees."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field, field_validator
from tajrobe_api.services.rooms import MeetingLink, Provider


class CreateHoldRequest(BaseModel):
    offering_id: uuid.UUID
    start_time_utc: datetime


class SlotHoldResponse(BaseModel):
    hold_id: uuid.UUID
    expires_at_utc: datetime
    remaining_seconds: int


class HeldTime(BaseModel):
    """What the booking page needs: the time being kept and what it is for."""

    id: uuid.UUID
    expires_at_utc: datetime
    start_time_utc: datetime
    end_time_utc: datetime
    mentor_id: uuid.UUID
    mentor_name: str
    offering_title: str
    price_toman: int
    intake_questions: list[str]


class CreateBookingRequest(BaseModel):
    hold_id: uuid.UUID
    pre_session_goal: str = Field(min_length=10, max_length=4000)
    answers: list[str] = Field(default_factory=list, max_length=5)
    attachment_file_ids: list[str] = Field(default_factory=list, max_length=5)


class BookingResponse(BaseModel):
    booking_id: uuid.UUID
    booking_code: str
    status: str
    checkout_url: str | None = None


class AttachedFile(BaseModel):
    file_id: str
    file_name: str


class ProposedTime(BaseModel):
    start_time_utc: datetime
    end_time_utc: datetime


class Preparation(BaseModel):
    """What the mentor reads before the session."""

    situation: str = Field(default="", max_length=3000)
    questions: list[str] = Field(default_factory=list, max_length=7)

    @field_validator("questions")
    @classmethod
    def _short(cls, value: list[str]) -> list[str]:
        kept = [q.strip() for q in value if q.strip()]
        if any(len(q) > 300 for q in kept):
            raise ValueError("a question has at most 300 characters")
        return kept


class PreparationDraft(BaseModel):
    questions: list[str]


class BookingDetailResponse(BaseModel):
    id: uuid.UUID
    booking_code: str
    status: str
    role: str  # which side the caller is on: mentee or mentor
    mentor_id: uuid.UUID
    mentor_name: str
    mentee_name: str | None = None
    offering_title: str
    start_time_utc: datetime
    end_time_utc: datetime
    room: Provider | None = None  # which service the link belongs to
    has_meeting_link: bool  # the link itself is handed over on joining, which records attendance
    price_toman: int
    pre_session_goal: str
    intake_questions: list[str]
    intake_answers: list[str]
    files: list[AttachedFile]
    preparation: Preparation | None = None
    escrow_held: bool
    paid: bool
    receipt_id: str | None = None
    checkout_url: str | None = None
    payment_due_at: datetime | None = None
    dispute_deadline_at: datetime | None = None
    reschedule_proposals: list[ProposedTime]
    has_connection_rescheduled: bool = False
    refund_amount_toman: int | None = None
    cancelled_by: str | None = None
    cancellation_reason: str | None = None


class CancelRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=255)


class ProposeTimesRequest(BaseModel):
    start_times_utc: list[datetime] = Field(min_length=1, max_length=3)


class AcceptTimeRequest(BaseModel):
    selected_slot_index: int = Field(ge=0, le=2)


class ConnectionProblemRequest(BaseModel):
    new_start_utc: datetime


class MeetingLinkRequest(BaseModel):
    meeting_url: MeetingLink = Field(min_length=1, max_length=500)


class JoinResponse(BaseModel):
    meeting_url: str | None  # none until the mentor adds one


class AttendanceRecordResponse(BaseModel):
    role: str
    joined_at: datetime

    model_config = {"from_attributes": True}
