"""Group sessions as a visitor, an attendee and the mentor see them."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field
from tajrobe_api.services.rooms import MeetingLink


class CreateOfficeHourRequest(BaseModel):
    topic: str = Field(min_length=5, max_length=255)
    description: str = Field(min_length=10, max_length=4000)
    start_time_utc: datetime
    end_time_utc: datetime
    capacity: int = Field(default=20, ge=1, le=20)
    price_per_seat_toman: int = Field(default=0, ge=0)
    meeting_url: MeetingLink | None = Field(default=None, max_length=500)


class RegisterSeatRequest(BaseModel):
    question_text: str | None = Field(default=None, min_length=5, max_length=1000)


class SubmitQuestionRequest(BaseModel):
    question_text: str = Field(min_length=5, max_length=1000)


class ToggleQuestionRequest(BaseModel):
    is_answered: bool


class QueuedQuestion(BaseModel):
    id: str
    question: str
    is_answered: bool


class OfficeHourResponse(BaseModel):
    id: uuid.UUID
    mentor_id: uuid.UUID
    mentor_name: str
    topic: str
    description: str
    start_time_utc: datetime
    end_time_utc: datetime
    capacity: int
    remaining_seats: int
    price_per_seat_toman: int
    status: str


class OfficeHourDetail(OfficeHourResponse):
    """For someone with a seat, or the mentor."""

    role: str  # attendee or mentor
    seat_status: str | None = None
    checkout_url: str | None = None
    meeting_url: str | None = None
    questions: list[QueuedQuestion] = Field(default_factory=list)
