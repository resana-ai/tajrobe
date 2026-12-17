"""Resolve approval details under Core's delegated identity without taking a slot."""

from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import AwareDatetime, BaseModel, ConfigDict
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.database import get_db
from tajrobe_api.errors import Problem
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.security.auth import AuthUser, booking_for
from tajrobe_api.security.core_auth import CurrentPrincipal, check_scope
from tajrobe_api.services.cancellation_engine import CancellationEngine
from tajrobe_api.services.mentor_service import MentorService

router = APIRouter(include_in_schema=False)
Action = Literal["ask_question", "book_session", "cancel_session"]


class ReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Action
    target: UUID
    start: AwareDatetime | None = None


class Review(BaseModel):
    action: Action
    target: UUID
    user_id: str
    org_id: str
    mentor_id: UUID
    mentor: str
    title: str
    price_toman: int
    start: AwareDatetime | None = None
    minutes: int | None = None
    code: str | None = None
    refund_toman: int | None = None
    role: Literal["mentor", "mentee"] | None = None
    unpaid: bool = False


@router.post("/v1/agent/review")
async def review(
    body: ReviewRequest,
    principal: CurrentPrincipal,
    db: Annotated[AsyncSession, Depends(get_db)],
    response: Response,
) -> Review:
    """Return only the fields needed for this person's approval in their current workspace."""
    response.headers["Cache-Control"] = "private, no-store"
    if not principal.assistant or not principal.org_id:
        raise HTTPException(403, "Core delegation required")
    writing = "questions" if body.action == "ask_question" else "bookings"
    check_scope(principal, f"tajrobe.{writing}:write")
    check_scope(
        principal,
        "tajrobe.bookings:read" if body.action == "cancel_session" else "tajrobe.mentors:read",
    )
    if (body.start is not None) != (body.action == "book_session"):
        raise HTTPException(422, "Only a booking needs a start time")
    now = datetime.now(UTC)
    missing = HTTPException(404, "No matching record")
    booking = None
    if body.action == "cancel_session":
        booking, role = await booking_for(db, body.target, AuthUser.of(principal))
        if booking.org_id != principal.org_id:
            raise missing
        if booking.status not in {"confirmed", "awaiting_payment"} or booking.start_time_utc <= now:
            raise HTTPException(409, "This booking cannot be cancelled")
    offering = await db.get(Offering, booking.offering_id if booking else body.target)
    if offering is None:
        raise missing
    mentor = await db.get(MentorProfile, offering.mentor_id)
    if mentor is None:
        raise missing
    details = Review(
        action=body.action,
        target=body.target,
        user_id=principal.sub,
        org_id=principal.org_id,
        mentor_id=mentor.id,
        mentor=mentor.display_name,
        title=offering.title,
        price_toman=0 if offering.is_free else offering.price_toman,
    )
    if booking is not None:
        if booking.mentor_id != mentor.id:
            raise missing
        details.start = booking.start_time_utc
        details.minutes = int((booking.end_time_utc - booking.start_time_utc).total_seconds() // 60)
        details.role, details.code = role, booking.booking_code
        details.price_toman = booking.price_toman_snapshotted
        details.unpaid = booking.status == "awaiting_payment"
        if not details.unpaid and booking.paid_at is not None:
            outcome = CancellationEngine.evaluate_cancellation(booking, role, now)
            details.refund_toman = outcome.refund_amount_toman
        return details
    kind = "short_question" if body.action == "ask_question" else "session_1on1"
    if not mentor.is_active or not offering.is_active or offering.offering_type != kind:
        raise missing
    if body.start is not None:
        slots = await MentorService(db).open_slots(
            mentor.id, "Asia/Tehran", 60, offering.duration_minutes
        )
        details.start = next(
            (t for slot in slots if (t := datetime.fromisoformat(slot.start_utc)) == body.start),
            None,
        )
        if details.start is None:
            raise Problem(409, "slot_unavailable", "This slot is unavailable")
        details.minutes = offering.duration_minutes
    return details
