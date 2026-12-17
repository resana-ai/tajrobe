"""Group sessions. Visitors see the topic and free seats; names, questions and links need a seat."""

import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.database import get_db
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.office_hour import OfficeHour
from tajrobe_api.routers.paging import Offset
from tajrobe_api.schemas.office_hour import (
    CreateOfficeHourRequest,
    OfficeHourDetail,
    OfficeHourResponse,
    QueuedQuestion,
    RegisterSeatRequest,
    SubmitQuestionRequest,
    ToggleQuestionRequest,
)
from tajrobe_api.security.auth import BookingsRead, BookingsWrite, MentorWrite, QuestionsWrite
from tajrobe_api.services.office_hour_service import OfficeHourService
from tajrobe_api.services.onboarding_service import MentorOnboardingService

router = APIRouter(prefix="/v1/office-hours", tags=["Group sessions"])
Db = Annotated[AsyncSession, Depends(get_db)]


async def _public(db: AsyncSession, s: OfficeHour) -> OfficeHourResponse:
    mentor = await db.get(MentorProfile, s.mentor_id)
    assert mentor is not None
    return OfficeHourResponse(
        id=s.id,
        mentor_id=s.mentor_id,
        mentor_name=mentor.display_name,
        topic=s.topic,
        description=s.description,
        start_time_utc=s.start_time_utc,
        end_time_utc=s.end_time_utc,
        capacity=s.capacity,
        remaining_seats=max(0, s.capacity - s.booked_count),
        price_per_seat_toman=s.price_per_seat_toman,
        status=s.status,
    )


async def _detail(db: AsyncSession, s: OfficeHour, user_id: str) -> OfficeHourDetail:
    public = await _public(db, s)
    mentor = await db.get(MentorProfile, s.mentor_id)
    seat = await OfficeHourService(db).seat_of(s.id, user_id)
    is_mentor = mentor is not None and mentor.user_id == user_id
    if not is_mentor and seat is None:
        raise not_found("Seat")
    inside = is_mentor or (seat is not None and seat.status == "registered")
    waiting = seat is not None and seat.status == "awaiting_payment"
    return OfficeHourDetail(
        **public.model_dump(),
        role="mentor" if is_mentor else "attendee",
        seat_status=seat.status if seat else None,
        checkout_url=seat.payment_url if seat and waiting else None,
        meeting_url=s.meeting_url if inside and s.status == "scheduled" else None,
        questions=[QueuedQuestion(**q) for q in s.question_queue] if inside else [],
    )


async def _own(db: AsyncSession, id_: uuid.UUID, user_id: str) -> OfficeHour:
    session = await OfficeHourService(db).get(id_)
    mentor = await db.get(MentorProfile, session.mentor_id)
    if mentor is None or mentor.user_id != user_id:
        raise not_found("Group session")
    return session


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_office_hour(
    user: MentorWrite, body: CreateOfficeHourRequest, db: Db
) -> OfficeHourDetail:
    mentor = await MentorOnboardingService(db).get_mentor_by_user_id(user.user_id)
    if mentor is None or not mentor.is_active:
        raise Problem(409, "mentor_profile_required", "Create your mentor profile first")
    session = await OfficeHourService(db).create(
        mentor,
        topic=body.topic,
        description=body.description,
        start=body.start_time_utc,
        end=body.end_time_utc,
        capacity=body.capacity,
        price_toman=body.price_per_seat_toman,
        meeting_url=body.meeting_url,
    )
    return await _detail(db, session, user.user_id)


@router.get(
    "",
    responses={
        200: {
            "headers": {
                "X-Total-Count": {
                    "schema": {"type": "integer"},
                    "description": "All matching public sessions before paging.",
                }
            }
        }
    },
)
async def list_office_hours(
    db: Db,
    response: Response,
    mentor_id: uuid.UUID | None = None,
    q: Annotated[str | None, Query(max_length=160)] = None,
    price: Literal["free", "paid"] | None = None,
    available: bool = False,
    offset: Offset = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
) -> list[OfficeHourResponse]:
    """Find upcoming sessions by public topic, description or mentor. Available sessions have seats and have not started."""
    rows, total = await OfficeHourService(db).upcoming(
        mentor_id=mentor_id, q=q, price=price, available=available, offset=offset, limit=limit
    )
    response.headers["X-Total-Count"] = str(total)
    return rows


@router.get("/{office_hour_id}")
async def get_office_hour(office_hour_id: uuid.UUID, db: Db) -> OfficeHourResponse:
    return await _public(db, await OfficeHourService(db).get(office_hour_id))


@router.get("/{office_hour_id}/seat")
async def get_my_seat(user: BookingsRead, office_hour_id: uuid.UUID, db: Db) -> OfficeHourDetail:
    """For attendees and the mentor: the link, the question queue and the seat's status."""
    return await _detail(db, await OfficeHourService(db).get(office_hour_id), user.user_id)


@router.post("/{office_hour_id}/register", status_code=status.HTTP_201_CREATED)
async def register_seat(
    user: BookingsWrite, office_hour_id: uuid.UUID, body: RegisterSeatRequest, db: Db
) -> OfficeHourDetail:
    service = OfficeHourService(db)
    await service.register(office_hour_id, user.user_id, user.org_id, body.question_text)
    return await _detail(db, await service.get(office_hour_id), user.user_id)


@router.delete("/{office_hour_id}/seat")
async def cancel_seat(user: BookingsWrite, office_hour_id: uuid.UUID, db: Db) -> OfficeHourDetail:
    service = OfficeHourService(db)
    await service.cancel_seat(office_hour_id, user.user_id)
    return await _detail(db, await service.get(office_hour_id), user.user_id)


@router.post("/{office_hour_id}/cancel")
async def cancel_office_hour(
    user: MentorWrite, office_hour_id: uuid.UUID, db: Db
) -> OfficeHourDetail:
    await _own(db, office_hour_id, user.user_id)
    return await _detail(db, await OfficeHourService(db).cancel(office_hour_id), user.user_id)


@router.post("/{office_hour_id}/questions")
async def submit_question(
    user: QuestionsWrite, office_hour_id: uuid.UUID, body: SubmitQuestionRequest, db: Db
) -> OfficeHourDetail:
    session = await OfficeHourService(db).ask(office_hour_id, user.user_id, body.question_text)
    return await _detail(db, session, user.user_id)


@router.patch("/{office_hour_id}/questions/{question_id}")
async def mark_question(
    user: MentorWrite,
    office_hour_id: uuid.UUID,
    question_id: str,
    body: ToggleQuestionRequest,
    db: Db,
) -> OfficeHourDetail:
    await _own(db, office_hour_id, user.user_id)
    session = await OfficeHourService(db).mark_answered(
        office_hour_id, question_id, body.is_answered
    )
    return await _detail(db, session, user.user_id)
