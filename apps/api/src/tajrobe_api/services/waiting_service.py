"""The waiting list: one notice, once, when a mentor with no open times has some again."""

import uuid

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.events.outbox import notify
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.offering import Offering
from tajrobe_api.models.waiting import WaitingEntry
from tajrobe_api.services.availability_engine import AvailabilityEngine
from tajrobe_api.services.people import may_contact

MAX_WAITING = 10
DAYS_AHEAD = 14  # what the mentor's page shows


class WaitingService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def _shortest(self, mentor_id: uuid.UUID) -> int | None:
        return await self.session.scalar(
            select(func.min(Offering.duration_minutes)).where(
                Offering.mentor_id == mentor_id,
                Offering.is_active,
                Offering.offering_type == "session_1on1",
            )
        )

    async def _has_times(self, mentor: MentorProfile) -> bool:
        minutes = await self._shortest(mentor.id)
        if minutes is None or not mentor.is_active:
            return False
        return bool(
            await AvailabilityEngine(self.session).generate_open_slots(
                mentor, "Asia/Tehran", DAYS_AHEAD, minutes
            )
        )

    async def waits(self, mentor_id: uuid.UUID, user_id: str) -> bool:
        return (
            await self.session.scalar(
                select(WaitingEntry.id).where(
                    WaitingEntry.mentor_id == mentor_id, WaitingEntry.user_id == user_id
                )
            )
        ) is not None

    async def join(self, mentor_id: uuid.UUID, user_id: str) -> None:
        mentor = await self.session.get(MentorProfile, mentor_id)
        await may_contact(self.session, user_id, mentor)
        assert mentor is not None
        if await self._shortest(mentor_id) is None:
            raise not_found("Offering")
        if await self._has_times(mentor):
            raise Problem(409, "times_open", "This mentor has open times now. Choose one")
        if await self.waits(mentor_id, user_id):
            return
        waiting = await self.session.scalar(
            select(func.count(WaitingEntry.id)).where(WaitingEntry.user_id == user_id)
        )
        if (waiting or 0) >= MAX_WAITING:
            raise Problem(
                409, "waiting_limit", f"You already wait for {MAX_WAITING} mentors. Leave one first"
            )
        await self.session.execute(
            insert(WaitingEntry)
            .values(id=uuid.uuid4(), mentor_id=mentor_id, user_id=user_id)
            .on_conflict_do_nothing()
        )
        await self.session.commit()

    async def leave(self, mentor_id: uuid.UUID, user_id: str) -> None:
        await self.session.execute(
            delete(WaitingEntry).where(
                WaitingEntry.mentor_id == mentor_id, WaitingEntry.user_id == user_id
            )
        )
        await self.session.commit()

    async def tell(self) -> int:
        """Everyone hears at the same moment; the time goes to whoever books it first."""
        told = 0
        mentors = await self.session.scalars(
            select(MentorProfile).where(
                MentorProfile.id.in_(select(WaitingEntry.mentor_id).distinct())
            )
        )
        for mentor in mentors.all():
            if not await self._has_times(mentor):
                continue
            entries = (
                await self.session.scalars(
                    select(WaitingEntry)
                    .where(WaitingEntry.mentor_id == mentor.id)
                    .with_for_update(skip_locked=True)
                )
            ).all()
            for entry in entries:
                notify(
                    self.session,
                    entry.user_id,
                    "times_open",
                    title=("زمان تازه برای رزرو باز شد", "New times are open"),
                    body=(
                        "منتوری که منتظرش بودید زمان آزاد دارد. زودتر انتخاب کنید.",
                        "A mentor you wait for has open times. The first to book gets them.",
                    ),
                    path=f"/mentors/{mentor.id}",
                )
                await self.session.delete(entry)
                told += 1
            await self.session.commit()
        return told
