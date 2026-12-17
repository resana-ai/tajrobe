"""FastAPI router for Mentor Availability schedule rules, exceptions, and ICS calendar feeds."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.config import settings
from tajrobe_api.database import get_db
from tajrobe_api.models.availability import AvailabilityException, AvailabilityRule
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.schemas.availability import (
    AvailabilityExceptionItem,
    AvailabilityRuleItem,
    MentorAvailabilityResponse,
    UpdateAvailabilityRequest,
)
from tajrobe_api.security.auth import MentorCalendarRead, MentorRead, MentorWrite
from tajrobe_api.services.availability_engine import AvailabilityEngine
from tajrobe_api.services.calendar_feed import (
    CalendarFeedService,
    generate_calendar_token,
    verify_calendar_token,
)
from tajrobe_api.services.onboarding_service import MentorOnboardingService

router = APIRouter(tags=["Availability & Calendar"])


def feed_url(mentor_id: uuid.UUID) -> str | None:
    """A private link for calendar apps, which cannot sign in."""
    if not settings.calendar_feed_secret:
        return None
    base, token = settings.api_public_url.rstrip("/"), generate_calendar_token(mentor_id)
    return f"{base}/v1/mentors/{mentor_id}/calendar.ics?token={token}"


@router.get("/v1/mentors/me/availability", response_model=MentorAvailabilityResponse)
async def get_my_availability(
    user: MentorRead,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> MentorAvailabilityResponse:
    """Get authenticated mentor's recurring availability rules and date exceptions."""
    onboarding_service = MentorOnboardingService(db)
    mentor = await onboarding_service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account.",
        )

    engine = AvailabilityEngine(db)
    rules, exceptions = await engine.get_mentor_rules_and_exceptions(mentor.id)

    response.headers["Cache-Control"] = "private, no-store"
    return MentorAvailabilityResponse(
        mentor_id=mentor.id,
        timezone=mentor.timezone,
        calendar_feed_url=None if user.agent else feed_url(mentor.id),
        rules=[AvailabilityRuleItem.model_validate(r) for r in rules],
        exceptions=[AvailabilityExceptionItem.model_validate(e) for e in exceptions],
    )


@router.put("/v1/mentors/me/availability", response_model=MentorAvailabilityResponse)
async def update_my_availability(
    user: MentorWrite,
    request: UpdateAvailabilityRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> MentorAvailabilityResponse:
    """Replace weekly recurring availability rules and date overrides for the authenticated mentor."""
    onboarding_service = MentorOnboardingService(db)
    mentor = await onboarding_service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account.",
        )

    # Validate that start_time < end_time for rules
    for r in request.rules:
        if r.start_time_local >= r.end_time_local:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Rule start time ({r.start_time_local}) must be before end time ({r.end_time_local}).",
            )

    # Clear existing rules and exceptions
    await db.execute(delete(AvailabilityRule).where(AvailabilityRule.mentor_id == mentor.id))
    await db.execute(
        delete(AvailabilityException).where(AvailabilityException.mentor_id == mentor.id)
    )

    # Insert new rules
    new_rules = [
        AvailabilityRule(
            mentor_id=mentor.id,
            day_of_week=r.day_of_week,
            start_time_local=r.start_time_local,
            end_time_local=r.end_time_local,
            buffer_minutes=r.buffer_minutes,
            daily_max_sessions=r.daily_max_sessions,
        )
        for r in request.rules
    ]
    for nr in new_rules:
        db.add(nr)

    # Insert new exceptions
    new_exceptions = [
        AvailabilityException(
            mentor_id=mentor.id,
            exception_date=e.exception_date,
            is_available=e.is_available,
            start_time_local=e.start_time_local,
            end_time_local=e.end_time_local,
            reason=e.reason,
        )
        for e in request.exceptions
    ]
    for ne in new_exceptions:
        db.add(ne)

    await db.commit()

    response.headers["Cache-Control"] = "private, no-store"
    return MentorAvailabilityResponse(
        mentor_id=mentor.id,
        timezone=mentor.timezone,
        calendar_feed_url=feed_url(mentor.id),
        rules=[AvailabilityRuleItem.model_validate(r) for r in new_rules],
        exceptions=[AvailabilityExceptionItem.model_validate(e) for e in new_exceptions],
    )


@router.get("/v1/mentors/me/calendar.ics")
async def get_my_calendar_feed(
    user: MentorCalendarRead,
    db: AsyncSession = Depends(get_db),
) -> Response:
    """Download iCalendar (.ics) feed for authenticated mentor."""
    onboarding_service = MentorOnboardingService(db)
    mentor = await onboarding_service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account.",
        )

    feed_service = CalendarFeedService(db)
    content = await feed_service.generate_ics_feed(mentor)
    return Response(
        content=content,
        media_type="text/calendar; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="tajrobe-calendar.ics"',
            "Cache-Control": "private, no-store",
        },
    )


@router.get("/v1/mentors/{mentor_id}/calendar.ics")
async def get_public_tokenized_calendar_feed(
    mentor_id: uuid.UUID,
    token: str = Query(..., description="Tamper-proof calendar subscription token"),
    db: AsyncSession = Depends(get_db),
) -> Response:
    """Public tokenized calendar subscription endpoint for external calendar sync."""
    if not verify_calendar_token(mentor_id, token):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or expired calendar feed subscription token.",
        )

    mentor = await db.get(MentorProfile, mentor_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor not found.",
        )

    feed_service = CalendarFeedService(db)
    content = await feed_service.generate_ics_feed(mentor)
    return Response(
        content=content,
        media_type="text/calendar; charset=utf-8",
        headers={
            "Content-Disposition": 'inline; filename="tajrobe-calendar.ics"',
            "Cache-Control": "private, no-store",
        },
    )
