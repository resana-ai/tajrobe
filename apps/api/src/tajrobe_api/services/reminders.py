"""Reminders one day and one hour before a session. Core decides where each person gets them."""

from collections.abc import Sequence
from datetime import UTC, datetime, timedelta

from sqlalchemy import Text, cast, select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.events.outbox import notify
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.note import SessionNote
from tajrobe_api.models.office_hour import OfficeHour, OfficeHourSeat
from tajrobe_api.services.availability_engine import get_timezone_info

DAY, HOUR = timedelta(days=1), timedelta(hours=1)
# a reminder "one day before" is of no use when the start is nearly there
DAY_ENDS = timedelta(hours=3)

TITLES = {
    "day": ("جلسهٔ شما کمتر از یک روز دیگر است", "Your session is less than a day away"),
    "hour": ("جلسهٔ شما تا یک ساعت دیگر شروع می‌شود", "Your session starts within the hour"),
}


def due(start: datetime, made: datetime, sent: Sequence[str], now: datetime) -> str | None:
    """Which reminder to send now. Nobody is reminded of a thing they arranged a moment ago."""
    left = start - now
    if left <= timedelta(0):
        return None
    if left <= HOUR:
        return "hour" if "hour" not in sent and made <= start - HOUR else None
    if DAY_ENDS < left <= DAY and "day" not in sent and made <= start - DAY:
        return "day"
    return None


class ReminderService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def send(self, now: datetime | None = None) -> int:
        now = now or datetime.now(UTC)
        return await self._sessions(now) + await self._groups(now) + await self._steps(now)

    async def _sessions(self, now: datetime) -> int:
        rows = await self.session.scalars(
            select(SessionBooking)
            .where(SessionBooking.status == "confirmed")
            .where(SessionBooking.start_time_utc > now)
            .where(SessionBooking.start_time_utc <= now + DAY)
            .with_for_update(skip_locked=True)
        )
        sent = 0
        for booking in rows.all():
            kind = due(booking.start_time_utc, booking.created_at, booking.reminders_sent, now)
            if kind is None:
                continue
            mentor = await self.session.get(MentorProfile, booking.mentor_id)
            assert mentor is not None
            path = f"/sessions/{booking.id}"
            prepared = bool(booking.preparation)
            notify(
                self.session,
                booking.mentee_id,
                f"reminder_{kind}",
                title=TITLES[kind],
                body=("از صفحهٔ جلسه وارد شوید.", "Join from the session page.")
                if prepared or kind == "hour"
                else (
                    "برگهٔ آمادگی را پر کنید تا از وقتتان بیشتر بهره ببرید.",
                    "Fill in the preparation sheet to get more out of your time.",
                ),
                path=path,
            )
            notify(
                self.session,
                mentor.user_id,
                f"reminder_{kind}",
                title=TITLES[kind],
                body=("هدف و پرسش‌های جلسه را بخوانید.", "Read the goal and the questions.")
                if booking.meeting_url
                else ("لینک جلسه هنوز اضافه نشده است.", "The meeting link is still missing."),
                path=path,
            )
            booking.reminders_sent = [*booking.reminders_sent, kind]
            sent += 1
        await self.session.commit()
        return sent

    async def _steps(self, now: datetime) -> int:
        """Next steps that are due tomorrow and not done: one notice for each session, in the daytime."""
        here = now.astimezone(get_timezone_info("Asia/Tehran"))
        if not 8 <= here.hour < 21:
            return 0
        tomorrow = (here.date() + DAY).isoformat()
        rows = await self.session.execute(
            select(SessionNote, SessionBooking.mentee_id)
            .join(SessionBooking, SessionBooking.id == SessionNote.booking_id)
            .where(cast(SessionNote.action_items, Text).contains(f'"due_date": "{tomorrow}"'))
            .with_for_update(of=SessionNote, skip_locked=True)
        )
        sent = 0
        for note, mentee_id in rows.all():
            waiting = {
                i["id"]
                for i in note.action_items
                if i.get("due_date") == tomorrow
                and not i.get("completed")
                and i.get("reminded") != tomorrow
            }
            if not waiting:
                continue
            notify(
                self.session,
                mentee_id,
                "step_due",
                title=("یک گام بعدی برای فردا دارید", "You have a next step for tomorrow"),
                body=("گام‌های جلسه را ببینید.", "See the steps of your session."),
                path=f"/sessions/{note.booking_id}",
            )
            note.action_items = [
                {**i, "reminded": tomorrow} if i["id"] in waiting else i for i in note.action_items
            ]
            sent += 1
        await self.session.commit()
        return sent

    async def _groups(self, now: datetime) -> int:
        rows = await self.session.scalars(
            select(OfficeHour)
            .where(OfficeHour.status == "scheduled")
            .where(OfficeHour.start_time_utc > now)
            .where(OfficeHour.start_time_utc <= now + DAY)
            .with_for_update(skip_locked=True)
        )
        sent = 0
        for group in rows.all():
            kind = due(group.start_time_utc, group.created_at, group.reminders_sent, now)
            if kind is None:
                continue
            people = await self.session.scalars(
                select(OfficeHourSeat.user_id).where(
                    OfficeHourSeat.office_hour_id == group.id,
                    OfficeHourSeat.status == "registered",
                )
            )
            mentor = await self.session.get(MentorProfile, group.mentor_id)
            assert mentor is not None
            for person in {mentor.user_id, *people.all()}:
                notify(
                    self.session,
                    person,
                    f"reminder_{kind}",
                    title=TITLES[kind],
                    body=("جلسهٔ گروهی را ببینید.", "See the group session."),
                    path=f"/office-hours/{group.id}",
                )
            group.reminders_sent = [*group.reminders_sent, kind]
            sent += 1
        await self.session.commit()
        return sent
