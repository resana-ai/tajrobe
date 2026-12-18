"""Offering Management Service: creation, updates, pricing, and archiving of mentorship formats."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.schemas.onboarding import OfferingCreateRequest, OfferingUpdateRequest

VALID_DURATIONS = {15, 30, 45, 60, 90}


class OfferingManagementService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_offering_by_id(self, offering_id: uuid.UUID) -> Offering | None:
        """Fetch offering by ID."""
        return await self.db.get(Offering, offering_id)

    async def create_offering(self, mentor: MentorProfile, data: OfferingCreateRequest) -> Offering:
        """Create a new mentorship offering for the mentor."""
        if data.duration_minutes not in VALID_DURATIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Duration must be one of {sorted(VALID_DURATIONS)} minutes.",
            )

        if len(data.intake_questions) > 5:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A maximum of 5 pre-session intake questions is allowed.",
            )

        offering = Offering(
            mentor_id=mentor.id,
            offering_type=data.offering_type,
            title=data.title,
            description=data.description,
            duration_minutes=data.duration_minutes,
            price_toman=0 if data.is_free else data.price_toman,
            is_free=data.is_free or data.price_toman == 0,
            language=data.language,
            intake_questions=data.intake_questions,
            is_active=True,
            created_at=datetime.now(UTC),
        )
        self.db.add(offering)
        await self.db.commit()
        await self.db.refresh(offering)
        return offering

    async def update_offering(
        self, mentor: MentorProfile, offering_id: uuid.UUID, data: OfferingUpdateRequest
    ) -> Offering:
        """Update an existing offering belonging to the mentor."""
        offering = await self.get_offering_by_id(offering_id)
        if not offering or offering.mentor_id != mentor.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Offering with ID {offering_id} not found",
            )

        if data.duration_minutes is not None:
            if data.duration_minutes not in VALID_DURATIONS:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Duration must be one of {sorted(VALID_DURATIONS)} minutes.",
                )
            offering.duration_minutes = data.duration_minutes

        if data.title is not None:
            offering.title = data.title
        if data.description is not None:
            offering.description = data.description
        if data.price_toman is not None:
            offering.price_toman = data.price_toman
        if data.is_free:
            offering.price_toman = 0
        offering.is_free = offering.price_toman == 0
        if data.language is not None:
            offering.language = data.language
        if data.intake_questions is not None:
            if len(data.intake_questions) > 5:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="A maximum of 5 pre-session intake questions is allowed.",
                )
            offering.intake_questions = data.intake_questions
        if data.is_active is not None:
            offering.is_active = data.is_active

        await self.db.commit()
        await self.db.refresh(offering)
        return offering

    async def delete_or_archive_offering(
        self, mentor: MentorProfile, offering_id: uuid.UUID
    ) -> dict[str, str]:
        """Soft delete / deactivate an offering."""
        offering = await self.get_offering_by_id(offering_id)
        if not offering or offering.mentor_id != mentor.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Offering with ID {offering_id} not found",
            )

        offering.is_active = False
        await self.db.commit()
        return {"status": "archived", "id": str(offering_id)}
