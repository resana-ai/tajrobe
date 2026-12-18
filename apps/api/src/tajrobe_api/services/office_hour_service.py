"""Group sessions of up to 20 people. A paid seat is held while its payment is open."""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Literal

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem, not_found
from tajrobe_api.events.outbox import notify
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.office_hour import OfficeHour, OfficeHourSeat
from tajrobe_api.schemas.office_hour import OfficeHourResponse
from tajrobe_api.services import payments, rooms
from tajrobe_api.services.availability_engine import busy_times, lock_mentor
from tajrobe_api.services.hold_service import as_utc
from tajrobe_api.services.moderation_service import ModerationService
from tajrobe_api.services.people import may_contact, own_workspace
from tajrobe_api.services.text_normalizer import plain, sql_spelling

FULL_REFUND_BEFORE = timedelta(hours=24)
JOIN_EARLY = timedelta(minutes=15)


class OfficeHourService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(
        self,
        mentor: MentorProfile,
        *,
        topic: str,
        description: str,
        start: datetime,
        end: datetime,
        capacity: int,
        price_toman: int,
        meeting_url: str | None,
    ) -> OfficeHour:
        start, end, now = as_utc(start), as_utc(end), datetime.now(UTC)
        if start <= now or not timedelta(minutes=15) <= end - start <= timedelta(hours=4):
            raise Problem(422, "bad_time", "Choose a future time lasting 15 minutes to 4 hours")
        await lock_mentor(self.db, mentor.id)
        if await busy_times(self.db, mentor.id, start, end):
            raise Problem(409, "slot_unavailable", "You already have something at this time")
        session = OfficeHour(
            id=uuid.uuid4(),
            mentor_id=mentor.id,
            topic=topic,
            description=description,
            start_time_utc=start,
            end_time_utc=end,
            capacity=capacity,
            booked_count=0,
            price_per_seat_toman=price_toman,
            status="scheduled",
            meeting_url=meeting_url or mentor.meeting_url or rooms.new_room(),
            question_queue=[],
        )
        self.db.add(session)
        await self.db.commit()
        return session

    async def get(self, id_: uuid.UUID, *, lock: bool = False) -> OfficeHour:
        stmt = select(OfficeHour).where(OfficeHour.id == id_)
        if lock:
            stmt = stmt.with_for_update().execution_options(populate_existing=True)
        session = await self.db.scalar(stmt)
        if session is None:
            raise not_found("Group session")
        return session

    async def upcoming(
        self,
        *,
        mentor_id: uuid.UUID | None = None,
        q: str | None = None,
        price: Literal["free", "paid"] | None = None,
        available: bool = False,
        offset: int = 0,
        limit: int = 100,
    ) -> tuple[list[OfficeHourResponse], int]:
        """Only public listings. Seat details, links and the private queue never enter this query."""
        now = datetime.now(UTC)
        stmt = (
            select(
                OfficeHour.id,
                OfficeHour.mentor_id,
                MentorProfile.display_name.label("mentor_name"),
                OfficeHour.topic,
                OfficeHour.description,
                OfficeHour.start_time_utc,
                OfficeHour.end_time_utc,
                OfficeHour.capacity,
                func.greatest(0, OfficeHour.capacity - OfficeHour.booked_count).label(
                    "remaining_seats"
                ),
                OfficeHour.price_per_seat_toman,
                OfficeHour.status,
            )
            .join(MentorProfile, MentorProfile.id == OfficeHour.mentor_id)
            .where(
                OfficeHour.status == "scheduled",
                OfficeHour.end_time_utc > now,
                MentorProfile.is_active.is_(True),
            )
        )
        if mentor_id:
            stmt = stmt.where(OfficeHour.mentor_id == mentor_id)
        if available:
            stmt = stmt.where(
                OfficeHour.start_time_utc > now, OfficeHour.booked_count < OfficeHour.capacity
            )
        if price:
            fee = OfficeHour.price_per_seat_toman
            stmt = stmt.where(fee == 0 if price == "free" else fee > 0)
        if q and q.strip():
            if not any(c.isalnum() for c in q):
                return [], 0
            text = sql_spelling(
                func.concat_ws(
                    " ", OfficeHour.topic, OfficeHour.description, MentorProfile.display_name
                )
            )
            words = dict.fromkeys(plain(q).split())
            if not words:
                return [], 0
            for word in words:
                stmt = stmt.where(text.contains(word, autoescape=True))
        total = await self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        page = stmt.order_by(OfficeHour.start_time_utc, OfficeHour.id).limit(limit).offset(offset)
        rows = await self.db.execute(page)
        return [OfficeHourResponse.model_validate(row) for row in rows.mappings()], total or 0

    async def seat_of(self, id_: uuid.UUID, user_id: str) -> OfficeHourSeat | None:
        return await self.db.scalar(
            select(OfficeHourSeat).where(
                OfficeHourSeat.office_hour_id == id_, OfficeHourSeat.user_id == user_id
            )
        )

    async def _recount(self, session: OfficeHour) -> int:
        await self.db.flush()
        taken = await self.db.scalar(
            select(func.count(OfficeHourSeat.id))
            .where(OfficeHourSeat.office_hour_id == session.id)
            .where(
                or_(
                    OfficeHourSeat.status == "registered",
                    and_(
                        OfficeHourSeat.status == "awaiting_payment",
                        OfficeHourSeat.payment_due_at > datetime.now(UTC),
                    ),
                )
            )
        )
        session.booked_count = taken or 0
        return session.booked_count

    async def register(
        self, id_: uuid.UUID, user_id: str, org_id: str | None, question: str | None
    ) -> OfficeHourSeat:
        org_id = await own_workspace(user_id, org_id)
        session = await self.get(id_, lock=True)
        await may_contact(self.db, user_id, await self.db.get(MentorProfile, session.mentor_id))
        if session.status != "scheduled" or session.start_time_utc <= datetime.now(UTC):
            raise Problem(409, "wrong_status", "This group session is not open for registration")
        seat = await self.seat_of(id_, user_id)
        if seat is not None and seat.status in ("registered", "awaiting_payment"):
            raise Problem(409, "already_registered", "You already have a seat")
        if await self._recount(session) >= session.capacity:
            raise Problem(409, "full", "This group session is full")
        if seat is not None:
            if seat.paid_at is not None:  # its refund is on record; a second payment needs a new id
                raise Problem(409, "seat_cancelled", "You cancelled this seat")
            await self.db.delete(seat)
            await self.db.flush()
        price = session.price_per_seat_toman
        seat = OfficeHourSeat(
            id=uuid.uuid4(),
            office_hour_id=session.id,
            user_id=user_id,
            org_id=org_id,
            price_toman=price,
            status="awaiting_payment" if price else "registered",
        )
        self.db.add(seat)
        if question:
            self._queue(session, user_id, question)
        if price:
            await payments.open_checkout(seat, org_id=org_id, path=f"/office-hours/{session.id}")
        await self._recount(session)
        await self.db.commit()
        return seat

    async def paid(self, seat: OfficeHourSeat) -> None:
        session = await self.get(seat.office_hour_id, lock=True)
        on_time = session.status == "scheduled" and session.start_time_utc > datetime.now(UTC)
        if seat.status in ("awaiting_payment", "expired") and on_time:
            seat.status = "awaiting_payment"
            others = await self._recount(session)
            held = seat.payment_due_at is not None and seat.payment_due_at > datetime.now(UTC)
            if held or others < session.capacity:
                seat.status = "registered"
                await self._recount(session)
                return
        if seat.status != "cancelled":
            seat.status = "expired"
        await payments.refund(self.db, seat, seat.price_toman)
        await self._recount(session)

    async def cancel_seat(
        self, id_: uuid.UUID, user_id: str, *, commit: bool = True
    ) -> OfficeHourSeat:
        session = await self.get(id_, lock=True)
        seat = await self.seat_of(id_, user_id)
        now = datetime.now(UTC)
        if seat is None or seat.status not in ("registered", "awaiting_payment"):
            raise not_found("Seat")
        if session.start_time_utc <= now:
            raise Problem(409, "wrong_status", "This group session has started")
        seat.status = "cancelled"
        if session.start_time_utc - now >= FULL_REFUND_BEFORE:
            back = seat.price_toman
        else:
            back = seat.price_toman // 2
        await payments.refund(self.db, seat, back)
        await payments.owe_mentor(self.db, seat, session.mentor_id, seat.price_toman - back)
        seat.settled_at = now
        await self._recount(session)
        if commit:
            await self.db.commit()
        return seat

    async def cancel(self, id_: uuid.UUID, *, commit: bool = True) -> OfficeHour:
        """The mentor calls it off: every paid seat is owed back in full."""
        session = await self.get(id_, lock=True)
        if session.status != "scheduled" or session.start_time_utc <= datetime.now(UTC):
            raise Problem(
                409, "wrong_status", "Only a group session that has not started can be cancelled"
            )
        session.status = "cancelled"
        seats = await self.db.scalars(
            select(OfficeHourSeat)
            .where(OfficeHourSeat.office_hour_id == id_)
            .where(OfficeHourSeat.status.in_(["registered", "awaiting_payment"]))
        )
        for seat in seats.all():
            seat.status, seat.settled_at = "cancelled", datetime.now(UTC)
            await payments.refund(self.db, seat, seat.price_toman)
            notify(
                self.db,
                seat.user_id,
                "group_session_cancelled",
                title=("جلسهٔ گروهی لغو شد", "A group session was cancelled"),
                body=("جزئیات را ببینید.", "See the details."),
                path=f"/office-hours/{id_}",
            )
        if commit:
            await self.db.commit()
        return session

    def _queue(self, session: OfficeHour, user_id: str, question: str) -> None:
        session.question_queue = [
            *(session.question_queue or []),
            {
                "id": str(uuid.uuid4()),
                "user_id": user_id,
                "question": ModerationService.sanitize_text(question.strip()),
                "created_at": datetime.now(UTC).isoformat(),
                "is_answered": False,
            },
        ]
        session.updated_at = datetime.now(UTC)

    async def ask(self, id_: uuid.UUID, user_id: str, question: str) -> OfficeHour:
        seat = await self.seat_of(id_, user_id)
        if seat is None or seat.status != "registered":
            raise Problem(403, "seat_required", "Register for this group session first")
        session = await self.get(id_, lock=True)
        self._queue(session, user_id, question)
        await self.db.commit()
        return session

    async def mark_answered(self, id_: uuid.UUID, question_id: str, answered: bool) -> OfficeHour:
        session = await self.get(id_, lock=True)
        if not any(q["id"] == question_id for q in session.question_queue):
            raise not_found("Question")
        session.question_queue = [
            {**q, "is_answered": answered} if q["id"] == question_id else dict(q)
            for q in session.question_queue
        ]
        await self.db.commit()
        return session

    async def sweep(self, now: datetime | None = None) -> int:
        """Free unpaid seats, close finished sessions, and a day later record what mentors are owed."""
        now = now or datetime.now(UTC)
        changed = 0
        unpaid = await self.db.scalars(
            select(OfficeHourSeat)
            .where(OfficeHourSeat.status == "awaiting_payment")
            .where(OfficeHourSeat.payment_due_at <= now)
        )
        for seat in unpaid.all():
            seat.status = "expired"
            await self._recount(await self.get(seat.office_hour_id, lock=True))
            changed += 1
        over = await self.db.scalars(
            select(OfficeHour)
            .where(OfficeHour.status == "scheduled", OfficeHour.end_time_utc <= now)
            .with_for_update(skip_locked=True)
        )
        for session in over.all():
            session.status = "completed"
            changed += 1
        await self.db.flush()
        due = await self.db.execute(
            select(OfficeHourSeat, OfficeHour.mentor_id)
            .join(OfficeHour, OfficeHour.id == OfficeHourSeat.office_hour_id)
            .where(OfficeHour.status == "completed")
            .where(OfficeHour.end_time_utc <= now - timedelta(hours=24))
            .where(OfficeHourSeat.status == "registered", OfficeHourSeat.settled_at.is_(None))
        )
        for seat, mentor_id in due.all():
            await payments.owe_mentor(self.db, seat, mentor_id, seat.price_toman)
            seat.settled_at = now
            changed += 1
        await self.db.commit()
        return changed
