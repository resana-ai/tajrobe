"""Private, paged results for the signed-in person's sessions and questions.

The search term travels in a POST body. Avoid emitting it in access logs, query
strings or analytics. The only data returned is for the current user's cards.
"""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.models.question import QuestionThread
from tajrobe_api.services.text_normalizer import plain, sql_spelling


class HistorySearch(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    query: str = Field(min_length=1, max_length=160)
    role: Literal["mentee", "mentor"] = "mentee"
    offset: int = Field(default=0, ge=0, le=100_000)
    limit: int = Field(default=10, ge=1, le=25)

    @field_validator("query")
    @classmethod
    def check_query(cls, query: str) -> str:
        if not plain(query).split() or not any(c.isalnum() for c in query):
            raise ValueError("Enter a name, topic or word")
        return query


class HistoryItem(BaseModel):
    id: UUID
    title: str
    contact: str | None
    status: str
    at: datetime


class HistoryPage(BaseModel):
    items: list[HistoryItem]
    total: int


async def history(
    db: AsyncSession, person: str, request: HistorySearch, kind: Literal["bookings", "questions"]
) -> HistoryPage:
    mentor = request.role == "mentor"
    if kind == "bookings":
        model = SessionBooking
        moment = SessionBooking.start_time_utc
        hidden = ("awaiting_payment", "expired")
        searchable = [Offering.title, SessionBooking.booking_code]
    else:
        model = QuestionThread
        moment = QuestionThread.created_at
        hidden = ("awaiting_payment", "unpaid")
        searchable = [
            Offering.title,
            QuestionThread.question_text,
            QuestionThread.question_transcript,
            QuestionThread.answer_text,
        ]
    contact = model.mentee_name if mentor else MentorProfile.display_name
    statement = (
        select(
            model.id,
            Offering.title,
            contact.label("contact"),
            model.status,
            moment.label("at"),
        )
        .select_from(model)
        .join(MentorProfile, MentorProfile.id == model.mentor_id)
        .join(Offering, Offering.id == model.offering_id)
    )
    if mentor:
        statement = statement.where(MentorProfile.user_id == person, model.status.not_in(hidden))
    else:
        statement = statement.where(model.mentee_id == person)
    expression = sql_spelling(func.concat_ws(" ", contact, *searchable))
    for word in dict.fromkeys(plain(request.query).split()):
        statement = statement.where(expression.contains(word, autoescape=True))
    total = await db.scalar(select(func.count()).select_from(statement.subquery()))
    page = statement.order_by(moment.desc(), model.id).limit(request.limit).offset(request.offset)
    rows = await db.execute(page)
    return HistoryPage(
        items=[HistoryItem.model_validate(r) for r in rows.mappings()], total=total or 0
    )
