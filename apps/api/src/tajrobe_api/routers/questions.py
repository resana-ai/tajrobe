"""Short questions, and the files and recordings people attach."""

import uuid
from datetime import UTC, datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.database import get_db
from tajrobe_api.errors import not_found
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.question import QuestionThread
from tajrobe_api.routers.paging import Offset
from tajrobe_api.security.auth import MentorWrite, QuestionsRead, QuestionsWrite
from tajrobe_api.services import files
from tajrobe_api.services.history_search import HistoryPage, HistorySearch, history
from tajrobe_api.services.question_service import MAX_TRANSCRIPT_TRIES, QuestionService

router = APIRouter(tags=["Questions"])
Db = Annotated[AsyncSession, Depends(get_db)]


class AskRequest(BaseModel):
    offering_id: uuid.UUID
    question_text: str = Field(default="", max_length=1500)
    question_audio_file_id: str | None = None


class AnswerRequest(BaseModel):
    answer_text: str | None = Field(default=None, max_length=10_000)
    answer_audio_file_id: str | None = None


class DeclineRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=255)


class QuestionResponse(BaseModel):
    id: uuid.UUID
    role: str
    mentor_id: uuid.UUID
    mentor_name: str
    mentee_name: str | None = None
    question_text: str
    question_transcript: str | None = None
    transcript_status: Literal["waiting", "ready", "unavailable"] | None = None
    has_question_audio: bool
    price_toman: int
    paid: bool
    status: str
    deadline_at_utc: datetime
    checkout_url: str | None = None
    answer_text: str | None = None
    has_answer_audio: bool
    answered_at_utc: datetime | None = None
    decline_reason: str | None = None
    created_at: datetime


class UploadResponse(BaseModel):
    file_id: str
    file_name: str
    content_type: str


async def shown(db: AsyncSession, q: QuestionThread, role: str) -> QuestionResponse:
    mentor = await db.get(MentorProfile, q.mentor_id)
    assert mentor is not None
    unpaid = role == "mentee" and q.status == "awaiting_payment"
    transcript = (q.question_transcript or "").strip() or None
    speech: Literal["waiting", "ready", "unavailable"] | None = None
    if q.question_audio_file_id and q.status not in {"awaiting_payment", "unpaid"}:
        if transcript:
            speech = "ready"
        elif q.status == "pending" and (
            q.transcript_tries < MAX_TRANSCRIPT_TRIES
            or (q.transcript_lease_until and q.transcript_lease_until > datetime.now(UTC))
        ):
            speech = "waiting"
        else:
            speech = "unavailable"
    return QuestionResponse(
        id=q.id,
        role=role,
        mentor_id=q.mentor_id,
        mentor_name=mentor.display_name,
        mentee_name=q.mentee_name if role == "mentor" else None,
        question_text=q.question_text,
        question_transcript=transcript,
        transcript_status=speech,
        has_question_audio=bool(q.question_audio_file_id),
        price_toman=q.price_toman,
        paid=q.paid_at is not None,
        status=q.status,
        deadline_at_utc=q.deadline_at_utc,
        checkout_url=q.payment_url if unpaid else None,
        answer_text=q.answer_text,
        has_answer_audio=bool(q.answer_audio_file_id),
        answered_at_utc=q.answered_at_utc,
        decline_reason=q.decline_reason,
        created_at=q.created_at,
    )


@router.post("/v1/files", status_code=status.HTTP_201_CREATED)
async def upload_file(user: QuestionsWrite, file: UploadFile, db: Db) -> UploadResponse:
    """A document for a session or a recording for a question, kept and scanned by Core."""
    stored = await files.store(db, user.user_id, file)
    return UploadResponse(
        file_id=stored.file_id, file_name=stored.file_name, content_type=stored.content_type
    )


@router.post("/v1/questions", status_code=status.HTTP_201_CREATED)
async def ask(user: QuestionsWrite, body: AskRequest, db: Db) -> QuestionResponse:
    question = await QuestionService(db).ask(
        user_id=user.user_id,
        offering_id=body.offering_id,
        text=body.question_text,
        audio_file_id=body.question_audio_file_id,
        org_id=user.org_id,
        name=user.display_name,
    )
    return await shown(db, question, "mentee")


@router.get("/v1/questions")
async def list_questions(
    user: QuestionsRead,
    db: Db,
    role: Literal["mentee", "mentor"] = "mentee",
    status: str | None = None,
    offset: Offset = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
) -> list[QuestionResponse]:
    rows = await QuestionService(db).list_for(user.user_id, role, status, offset, limit=limit)
    return [await shown(db, q, role) for q in rows]


@router.post("/v1/questions/search")
async def search_my_questions(user: QuestionsRead, db: Db, body: HistorySearch) -> HistoryPage:
    """Search all my questions by topic, contact or question text, then return a page."""
    return await history(db, user.user_id, body, "questions")


@router.get("/v1/questions/{question_id}")
async def get_question(user: QuestionsRead, question_id: uuid.UUID, db: Db) -> QuestionResponse:
    return await shown(db, *await QuestionService(db).get(question_id, user.user_id))


@router.get("/v1/questions/{question_id}/audio/{part}")
async def open_recording(
    user: QuestionsRead, question_id: uuid.UUID, part: Literal["question", "answer"], db: Db
) -> dict[str, str]:
    question, _ = await QuestionService(db).get(question_id, user.user_id)
    file_id = (
        question.question_audio_file_id if part == "question" else question.answer_audio_file_id
    )
    if file_id is None:
        raise not_found("Recording")
    return {"url": await files.link(file_id)}


@router.post("/v1/questions/{question_id}/answer")
async def answer(
    user: MentorWrite, question_id: uuid.UUID, body: AnswerRequest, db: Db
) -> QuestionResponse:
    question = await QuestionService(db).answer(
        question_id, user.user_id, body.answer_text, body.answer_audio_file_id
    )
    return await shown(db, question, "mentor")


@router.post("/v1/questions/{question_id}/decline")
async def decline(
    user: MentorWrite, question_id: uuid.UUID, body: DeclineRequest, db: Db
) -> QuestionResponse:
    question = await QuestionService(db).decline(question_id, user.user_id, body.reason)
    return await shown(db, question, "mentor")
