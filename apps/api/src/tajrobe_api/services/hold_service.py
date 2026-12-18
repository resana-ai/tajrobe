"""Keep one open time for one person for ten minutes while they fill in the booking."""

import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.models.hold import SlotHold
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.schemas.booking import CreateHoldRequest, HeldTime, SlotHoldResponse
from tajrobe_api.services.availability_engine import AvailabilityEngine, lock_mentor
from tajrobe_api.services.people import may_contact

HOLD_TTL_SECONDS = 600


def as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


class HoldService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create_hold(self, req: CreateHoldRequest, mentee_id: str) -> SlotHoldResponse:
        offering = await self.session.get(Offering, req.offering_id)
        if offering is None or not offering.is_active or offering.offering_type != "session_1on1":
            raise not_found("Offering")
        # the mentor's row is locked, so two people cannot take the same time
        mentor = await lock_mentor(self.session, offering.mentor_id)
        await may_contact(self.session, mentee_id, mentor)
        assert mentor is not None
        # choosing another time lets go of the previous one
        await self.session.execute(
            update(SlotHold)
            .where(SlotHold.mentee_id == mentee_id, SlotHold.mentor_id == mentor.id)
            .where(SlotHold.status == "active")
            .values(status="released")
        )
        start, now = as_utc(req.start_time_utc), datetime.now(UTC)
        await AvailabilityEngine(self.session).require_open(
            mentor, start, offering.duration_minutes
        )
        hold = SlotHold(
            id=uuid.uuid4(),
            offering_id=offering.id,
            mentor_id=mentor.id,
            mentee_id=mentee_id,
            start_time_utc=start,
            end_time_utc=start + timedelta(minutes=offering.duration_minutes),
            expires_at_utc=now + timedelta(seconds=HOLD_TTL_SECONDS),
            status="active",
        )
        self.session.add(hold)
        await self.session.commit()
        return SlotHoldResponse(
            hold_id=hold.id,
            expires_at_utc=hold.expires_at_utc,
            remaining_seconds=HOLD_TTL_SECONDS,
        )

    async def read(self, hold_id: uuid.UUID, mentee_id: str) -> HeldTime:
        hold = await self.session.get(SlotHold, hold_id)
        if hold is None or hold.mentee_id != mentee_id:
            raise not_found("Held time")
        if hold.status != "active" or as_utc(hold.expires_at_utc) <= datetime.now(UTC):
            raise Problem(410, "hold_expired", "This time is no longer held. Choose a time again")
        offering = await self.session.get_one(Offering, hold.offering_id)
        mentor = await self.session.get_one(MentorProfile, hold.mentor_id)
        return HeldTime(
            id=hold.id,
            expires_at_utc=hold.expires_at_utc,
            start_time_utc=hold.start_time_utc,
            end_time_utc=hold.end_time_utc,
            mentor_id=mentor.id,
            mentor_name=mentor.display_name,
            offering_title=offering.title,
            price_toman=0 if offering.is_free else offering.price_toman,
            intake_questions=offering.intake_questions or [],
        )
