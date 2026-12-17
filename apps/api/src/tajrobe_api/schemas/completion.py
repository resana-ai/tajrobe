"""Notes, next steps and reviews."""

import uuid
from datetime import date, datetime

from pydantic import BaseModel, Field, field_validator


class ActionItemSchema(BaseModel):
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:8], max_length=40)
    title: str = Field(min_length=1, max_length=200)
    completed: bool = False
    due_date: str | None = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")

    @field_validator("due_date")
    @classmethod
    def _a_day_of_the_calendar(cls, value: str | None) -> str | None:
        if value is not None:
            date.fromisoformat(value)
        return value


class CreateSessionNoteRequest(BaseModel):
    mentor_notes: str = Field(min_length=5, max_length=20_000)
    action_items: list[ActionItemSchema] = Field(default_factory=list, max_length=20)


class DraftNotesRequest(BaseModel):
    raw_notes: str = Field(min_length=20, max_length=20_000)


class DraftNotesResponse(BaseModel):
    """An AI draft. The mentor edits it and saves it, or throws it away."""

    mentor_notes: str
    action_items: list[str]


class UpdateActionItemRequest(BaseModel):
    item_id: str
    completed: bool


class SessionNoteResponse(BaseModel):
    booking_id: uuid.UUID
    mentor_notes: str
    action_items: list[ActionItemSchema]
    created_at: datetime

    model_config = {"from_attributes": True}


class CreateReviewRequest(BaseModel):
    rating: int = Field(ge=1, le=5)
    review_text: str = Field(min_length=3, max_length=4000)


class ReviewResponse(BaseModel):
    id: uuid.UUID
    booking_id: uuid.UUID
    mentor_id: uuid.UUID
    rating: int
    review_text: str
    created_at: datetime

    model_config = {"from_attributes": True}
