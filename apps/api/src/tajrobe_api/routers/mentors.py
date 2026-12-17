"""FastAPI router for Mentor Discovery, Profile, and Availability."""

import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.database import get_db
from tajrobe_api.routers.paging import Offset
from tajrobe_api.schemas.mentor import (
    AvailabilitySlotsResponse,
    GuidedMatchRequest,
    GuidedMatchResponse,
    MentorDetailResponse,
    MentorListResponse,
    PublicReview,
)
from tajrobe_api.security.auth import BookingsRead, BookingsWrite, MaybeSignedIn
from tajrobe_api.services import favourites
from tajrobe_api.services.match_engine import MatchEngine
from tajrobe_api.services.mentor_service import MentorService
from tajrobe_api.services.waiting_service import WaitingService

router = APIRouter(prefix="/v1/mentors", tags=["Mentors"])


@router.get("", response_model=MentorListResponse)
async def search_mentors(
    query: str | None = Query(None, description="Search keyword"),
    role: str | None = Query(None, description="Role filter"),
    skill: str | None = Query(None, description="Skill filter"),
    language: str | None = Query(None, description="Language filter (fa, en, both)"),
    max_price: int | None = Query(None, description="Max price in Toman"),
    free_only: bool = Query(False, description="Only show free sessions"),
    verified: bool = Query(False, description="Only mentors with a confirmed work email"),
    min_years: int | None = Query(None, ge=0, le=60, description="Years of experience, at least"),
    sort: Literal["best", "price", "experience", "rating"] = Query("best"),
    cursor: str | None = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> MentorListResponse:
    """Faceted search and discovery for verified mentors."""
    service = MentorService(db)
    return await service.search_mentors(
        query=query,
        role=role,
        skill=skill,
        language=language,
        max_price=max_price,
        free_only=free_only,
        verified=verified,
        min_years=min_years,
        sort=sort,
        cursor=cursor,
        limit=limit,
    )


@router.post("/guided-match", response_model=GuidedMatchResponse)
async def guided_match(
    request: GuidedMatchRequest,
    user: MaybeSignedIn,
    db: AsyncSession = Depends(get_db),
) -> GuidedMatchResponse:
    """'Help me choose' guided matching engine."""
    engine = MatchEngine(db)
    return await engine.find_matches(request, explain=user is not None)


@router.get("/favourites", response_model=MentorListResponse)
async def my_favourite_mentors(
    user: BookingsRead, db: AsyncSession = Depends(get_db)
) -> MentorListResponse:
    """The mentors this person kept, also those who are away now."""
    return await MentorService(db).search_mentors(
        favourites_of=user.user_id, limit=favourites.MOST, times=False
    )


@router.get("/{mentor_id}", response_model=MentorDetailResponse)
async def get_mentor_profile(
    mentor_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> MentorDetailResponse:
    """Retrieve full public mentor profile and offerings."""
    service = MentorService(db)
    profile = await service.get_mentor_by_id(mentor_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mentor with ID {mentor_id} not found",
        )
    return profile


@router.get("/{mentor_id}/availability", response_model=AvailabilitySlotsResponse)
async def get_mentor_availability(
    mentor_id: uuid.UUID,
    timezone: str = Query("Asia/Tehran", description="Viewer target timezone"),
    days_ahead: int = Query(14, ge=1, le=60),
    duration: int = Query(45, ge=15, le=90, description="Minutes, from the offering"),
    db: AsyncSession = Depends(get_db),
) -> AvailabilitySlotsResponse:
    """Retrieve available booking slots in viewer timezone and Jalali calendar."""
    slots = await MentorService(db).open_slots(mentor_id, timezone, days_ahead, duration)
    return AvailabilitySlotsResponse(mentor_id=mentor_id, timezone=timezone, slots=slots)


@router.put("/{mentor_id}/favourite")
async def keep_mentor(
    user: BookingsWrite, mentor_id: uuid.UUID, db: AsyncSession = Depends(get_db)
) -> dict[str, bool]:
    await favourites.keep(db, user.user_id, mentor_id)
    return {"favourite": True}


@router.delete("/{mentor_id}/favourite")
async def let_mentor_go(
    user: BookingsWrite, mentor_id: uuid.UUID, db: AsyncSession = Depends(get_db)
) -> dict[str, bool]:
    await favourites.let_go(db, user.user_id, mentor_id)
    return {"favourite": False}


@router.get("/{mentor_id}/waiting")
async def am_i_waiting(
    user: BookingsRead, mentor_id: uuid.UUID, db: AsyncSession = Depends(get_db)
) -> dict[str, bool]:
    return {"waiting": await WaitingService(db).waits(mentor_id, user.user_id)}


@router.put("/{mentor_id}/waiting")
async def wait_for_times(
    user: BookingsWrite, mentor_id: uuid.UUID, db: AsyncSession = Depends(get_db)
) -> dict[str, bool]:
    """One notice when this mentor, who has no open times now, has some again."""
    await WaitingService(db).join(mentor_id, user.user_id)
    return {"waiting": True}


@router.delete("/{mentor_id}/waiting")
async def stop_waiting(
    user: BookingsWrite, mentor_id: uuid.UUID, db: AsyncSession = Depends(get_db)
) -> dict[str, bool]:
    await WaitingService(db).leave(mentor_id, user.user_id)
    return {"waiting": False}


@router.get("/{mentor_id}/reviews", response_model=list[PublicReview])
async def get_mentor_reviews(
    mentor_id: uuid.UUID, offset: Offset = 0, db: AsyncSession = Depends(get_db)
) -> list[PublicReview]:
    rows = await MentorService(db).reviews(mentor_id, offset=offset)
    return [PublicReview.model_validate(r) for r in rows]
