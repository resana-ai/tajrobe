"""FastAPI router for Mentor Dashboard, Profile Management, Verification, and Offerings."""

import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.database import get_db
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.payout import PayoutRecord
from tajrobe_api.routers.paging import Offset
from tajrobe_api.schemas.mentor import OfferingItem
from tajrobe_api.schemas.onboarding import (
    ConfirmEmailRequest,
    ConfirmEmailResponse,
    MentorApplyRequest,
    MentorProfileUpdateRequest,
    MentorSelfResponse,
    OfferingCreateRequest,
    OfferingUpdateRequest,
    VerifyEmailRequest,
    VerifyEmailResponse,
)
from tajrobe_api.security.auth import MentorRead, MentorWrite
from tajrobe_api.services.offering_service import OfferingManagementService
from tajrobe_api.services.onboarding_service import MentorOnboardingService

router = APIRouter(tags=["Mentor Dashboard"])


@router.get("/v1/mentors/me", response_model=MentorSelfResponse)
async def get_my_mentor_profile(
    user: MentorRead,
    db: AsyncSession = Depends(get_db),
) -> MentorSelfResponse:
    """Retrieve authenticated mentor's full profile and configured offerings."""
    service = MentorOnboardingService(db)
    mentor = await service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account. Please submit an application.",
        )
    return MentorSelfResponse.model_validate(mentor)


@router.post(
    "/v1/mentors/me", response_model=MentorSelfResponse, status_code=status.HTTP_201_CREATED
)
async def apply_or_create_mentor(
    user: MentorWrite,
    request: MentorApplyRequest,
    db: AsyncSession = Depends(get_db),
) -> MentorSelfResponse:
    """Apply as a mentor or create initial mentor profile."""
    service = MentorOnboardingService(db)
    return MentorSelfResponse.model_validate(await service.apply_as_mentor(user.user_id, request))


@router.put("/v1/mentors/me", response_model=MentorSelfResponse)
async def update_my_mentor_profile(
    user: MentorWrite,
    request: MentorProfileUpdateRequest,
    db: AsyncSession = Depends(get_db),
) -> MentorSelfResponse:
    """Update profile attributes, privacy display mode, or vacation mode."""
    service = MentorOnboardingService(db)
    mentor = await service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account.",
        )
    return MentorSelfResponse.model_validate(await service.update_profile(mentor, request))


@router.post("/v1/mentors/me/verify-email", response_model=VerifyEmailResponse)
async def request_work_email_verification(
    user: MentorWrite,
    request: VerifyEmailRequest,
    db: AsyncSession = Depends(get_db),
) -> VerifyEmailResponse:
    """Request corporate email verification passcode (OTP)."""
    service = MentorOnboardingService(db)
    mentor = await service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account.",
        )
    return await service.request_email_verification(mentor, request)


@router.post("/v1/mentors/me/confirm-email", response_model=ConfirmEmailResponse)
async def confirm_work_email_verification(
    user: MentorWrite,
    request: ConfirmEmailRequest,
    db: AsyncSession = Depends(get_db),
) -> ConfirmEmailResponse:
    """Verify submitted passcode and award verified employer status."""
    service = MentorOnboardingService(db)
    mentor = await service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account.",
        )
    return await service.confirm_email_verification(mentor, request)


@router.post("/v1/offerings", response_model=OfferingItem, status_code=status.HTTP_201_CREATED)
async def create_offering(
    user: MentorWrite,
    request: OfferingCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> OfferingItem:
    """Create a new mentorship offering format."""
    onboarding_service = MentorOnboardingService(db)
    mentor = await onboarding_service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account.",
        )

    offering_service = OfferingManagementService(db)
    return OfferingItem.model_validate(await offering_service.create_offering(mentor, request))


@router.put("/v1/offerings/{offering_id}", response_model=OfferingItem)
async def update_offering(
    user: MentorWrite,
    offering_id: uuid.UUID,
    request: OfferingUpdateRequest,
    db: AsyncSession = Depends(get_db),
) -> OfferingItem:
    """Update pricing, duration, questions, or status of an offering."""
    onboarding_service = MentorOnboardingService(db)
    mentor = await onboarding_service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account.",
        )

    offering_service = OfferingManagementService(db)
    return OfferingItem.model_validate(
        await offering_service.update_offering(mentor, offering_id, request)
    )


@router.delete("/v1/offerings/{offering_id}")
async def delete_offering(
    user: MentorWrite,
    offering_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    """Archive an offering."""
    onboarding_service = MentorOnboardingService(db)
    mentor = await onboarding_service.get_mentor_by_user_id(user.user_id)
    if not mentor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mentor profile not found for this account.",
        )

    offering_service = OfferingManagementService(db)
    return await offering_service.delete_or_archive_offering(mentor, offering_id)


class EarningItem(BaseModel):
    """``pending`` until Resana staff send the money; then ``transfer_ref`` is the bank reference."""

    id: uuid.UUID
    ref_type: str
    ref_id: uuid.UUID
    gross_amount_toman: int
    commission_amount_toman: int
    net_amount_toman: int
    status: str
    transfer_ref: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


@router.get("/v1/mentors/me/earnings", response_model=list[EarningItem])
async def list_my_earnings(
    user: MentorRead, offset: Offset = 0, db: AsyncSession = Depends(get_db)
) -> list[EarningItem]:
    rows = await db.scalars(
        select(PayoutRecord)
        .join(MentorProfile, MentorProfile.id == PayoutRecord.mentor_id)
        .where(MentorProfile.user_id == user.user_id)
        .order_by(PayoutRecord.created_at.desc(), PayoutRecord.id)
        .limit(200)
        .offset(offset)
    )
    return [EarningItem.model_validate(r) for r in rows.all()]
