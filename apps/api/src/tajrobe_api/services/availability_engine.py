"""Dual-timezone Availability Engine and Slot Generator with Holiday & Buffer enforcement."""

from __future__ import annotations

import datetime
import uuid
from zoneinfo import ZoneInfo

import jdatetime
from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.errors import Problem
from tajrobe_api.models.availability import AvailabilityException, AvailabilityRule
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.models.hold import SlotHold
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.office_hour import OfficeHour
from tajrobe_api.schemas.mentor import TimeSlot
from tajrobe_api.services.holiday_calendar import HolidayCalendar


def gregorian_to_iranian_day_of_week(dt: datetime.date) -> int:
    """Convert Python Gregorian weekday (Monday=0..Sunday=6) to Iranian week day (Shanbeh/Saturday=0..Jomeh/Friday=6)."""
    return (dt.weekday() + 2) % 7


def get_timezone_info(tz_name: str, dt_date: datetime.date | None = None) -> datetime.tzinfo:
    """Resolve tzinfo using ZoneInfo when available, with deterministic fallback for platforms without system tzdata."""
    try:
        return ZoneInfo(tz_name)
    except Exception:
        if tz_name in ("Asia/Tehran", "Iran"):
            return datetime.timezone(datetime.timedelta(hours=3, minutes=30))
        elif tz_name in ("Europe/Berlin", "CET", "CEST"):
            if dt_date:
                # European Daylight Saving Time: Last Sunday of March to last Sunday of October
                last_sun_march = 31 - ((datetime.date(dt_date.year, 3, 31).weekday() + 1) % 7)
                last_sun_oct = 31 - ((datetime.date(dt_date.year, 10, 31).weekday() + 1) % 7)
                is_dst = False
                if (
                    3 < dt_date.month < 10
                    or dt_date.month == 3
                    and dt_date.day >= last_sun_march
                    or dt_date.month == 10
                    and dt_date.day < last_sun_oct
                ):
                    is_dst = True
                return datetime.timezone(datetime.timedelta(hours=2 if is_dst else 1))
            return datetime.timezone(datetime.timedelta(hours=1))
        elif tz_name == "UTC":
            return datetime.UTC
        return datetime.timezone(datetime.timedelta(hours=3, minutes=30))


def convert_local_to_utc(dt_date: datetime.date, time_str: str, tz_name: str) -> datetime.datetime:
    """Convert a date and HH:MM string in a specific IANA timezone to UTC datetime, accounting for DST."""
    hours, minutes = map(int, time_str.split(":"))
    tz = get_timezone_info(tz_name, dt_date)
    local_dt = datetime.datetime(
        dt_date.year, dt_date.month, dt_date.day, hours, minutes, tzinfo=tz
    )
    return local_dt.astimezone(datetime.UTC)


def convert_utc_to_viewer_tz(
    utc_dt: datetime.datetime, viewer_tz_name: str
) -> tuple[datetime.datetime, str, str]:
    """Convert UTC datetime to viewer timezone and return (viewer_dt, time_formatted, jalali_date_str)."""
    viewer_tz = get_timezone_info(viewer_tz_name, utc_dt.date())
    viewer_dt = utc_dt.astimezone(viewer_tz)
    time_formatted = viewer_dt.strftime("%H:%M")

    # Jalali date representation
    j_date = jdatetime.date.fromgregorian(date=viewer_dt.date())
    jalali_formatted = f"{j_date.year:04d}/{j_date.month:02d}/{j_date.day:02d}"

    return viewer_dt, time_formatted, jalali_formatted


BUSY = ("confirmed", "in_progress")


async def busy_times(
    db: AsyncSession,
    mentor_id: uuid.UUID,
    start: datetime.datetime,
    end: datetime.datetime,
    *,
    except_booking: uuid.UUID | None = None,
    except_hold: uuid.UUID | None = None,
) -> list[tuple[datetime.datetime, datetime.datetime, bool]]:
    """What already fills the mentor's time in this window: ``(start, end, is a session)``."""
    now = datetime.datetime.now(datetime.UTC)
    bookings = await db.execute(
        select(SessionBooking.start_time_utc, SessionBooking.end_time_utc)
        .where(SessionBooking.mentor_id == mentor_id)
        .where(SessionBooking.id != (except_booking or uuid.UUID(int=0)))
        .where(SessionBooking.start_time_utc < end, SessionBooking.end_time_utc > start)
        .where(
            or_(
                SessionBooking.status.in_(BUSY),
                and_(
                    SessionBooking.status == "awaiting_payment",
                    SessionBooking.payment_due_at > now,
                ),
            )
        )
    )
    holds = await db.execute(
        select(SlotHold.start_time_utc, SlotHold.end_time_utc)
        .where(SlotHold.mentor_id == mentor_id)
        .where(SlotHold.id != (except_hold or uuid.UUID(int=0)))
        .where(SlotHold.status == "active", SlotHold.expires_at_utc > now)
        .where(SlotHold.start_time_utc < end, SlotHold.end_time_utc > start)
    )
    groups = await db.execute(
        select(OfficeHour.start_time_utc, OfficeHour.end_time_utc)
        .where(OfficeHour.mentor_id == mentor_id, OfficeHour.status == "scheduled")
        .where(OfficeHour.start_time_utc < end, OfficeHour.end_time_utc > start)
    )
    return [
        *((a, b, True) for a, b in bookings.all()),
        *((a, b, False) for a, b in holds.all()),
        *((a, b, False) for a, b in groups.all()),
    ]


class AvailabilityEngine:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_mentor_rules_and_exceptions(
        self, mentor_id: uuid.UUID
    ) -> tuple[list[AvailabilityRule], list[AvailabilityException]]:
        """Fetch all weekly rules and date-specific exceptions for a mentor."""
        rules = await self.db.scalars(
            select(AvailabilityRule).where(AvailabilityRule.mentor_id == mentor_id)
        )
        exceptions = await self.db.scalars(
            select(AvailabilityException).where(AvailabilityException.mentor_id == mentor_id)
        )
        return list(rules.all()), list(exceptions.all())

    async def generate_open_slots(
        self,
        mentor: MentorProfile,
        viewer_tz_name: str = "Asia/Tehran",
        days_ahead: int = 14,
        slot_duration_minutes: int = 45,
        except_booking: uuid.UUID | None = None,
    ) -> list[TimeSlot]:
        """Open times from the mentor's own weekly hours. A mentor who set no hours has none."""
        back_on = None
        if mentor.vacation_mode:
            if mentor.vacation_return_date is None:
                return []
            # The date picker sends Tehran midnight. In UTC this is still the previous day.
            tehran = get_timezone_info("Asia/Tehran")
            back_on = mentor.vacation_return_date.astimezone(tehran).date()
        now = datetime.datetime.now(datetime.UTC)
        rules, exceptions = await self.get_mentor_rules_and_exceptions(mentor.id)
        by_date = {e.exception_date: e for e in exceptions}
        busy = await busy_times(
            self.db,
            mentor.id,
            now,
            now + datetime.timedelta(days=days_ahead + 2),
            except_booking=except_booking,
        )
        length = datetime.timedelta(minutes=slot_duration_minutes)
        today = datetime.datetime.now(get_timezone_info(mentor.timezone)).date()
        slots: list[TimeSlot] = []

        for offset in range(1, days_ahead + 1):
            day = today + datetime.timedelta(days=offset)
            if back_on is not None and day < back_on:
                continue
            # (from, to, minutes between sessions, sessions a day)
            windows: list[tuple[str, str, int, int]]
            if exception := by_date.get(day):
                if not (
                    exception.is_available
                    and exception.start_time_local
                    and exception.end_time_local
                ):
                    continue
                windows = [(exception.start_time_local, exception.end_time_local, 15, 6)]
            elif HolidayCalendar.is_holiday(day):
                continue
            else:
                weekday = gregorian_to_iranian_day_of_week(day)
                windows = [
                    (r.start_time_local, r.end_time_local, r.buffer_minutes, r.daily_max_sessions)
                    for r in sorted(rules, key=lambda r: r.start_time_local)
                    if r.day_of_week == weekday
                ]
            for start_local, end_local, gap, daily_max in windows:
                start = convert_local_to_utc(day, start_local, mentor.timezone)
                end = convert_local_to_utc(day, end_local, mentor.timezone)
                left = daily_max - sum(1 for a, b, s in busy if s and a < end and b > start)
                while left > 0 and start + length <= end:
                    if start > now and not any(
                        a < start + length and b > start for a, b, _ in busy
                    ):
                        _, time_text, jalali = convert_utc_to_viewer_tz(start, viewer_tz_name)
                        slots.append(
                            TimeSlot(
                                start_utc=start.isoformat(),
                                end_utc=(start + length).isoformat(),
                                start_local_formatted=time_text,
                                jalali_date=jalali,
                            )
                        )
                        left -= 1
                    start += length + datetime.timedelta(minutes=gap)
        return slots

    async def require_open(
        self,
        mentor: MentorProfile,
        start: datetime.datetime,
        minutes: int,
        *,
        except_booking: uuid.UUID | None = None,
    ) -> None:
        """Refuse a time the mentor has not offered or that somebody already took."""
        slots = await self.generate_open_slots(
            mentor, days_ahead=60, slot_duration_minutes=minutes, except_booking=except_booking
        )
        if not any(datetime.datetime.fromisoformat(s.start_utc) == start for s in slots):
            raise Problem(409, "slot_unavailable", "This time is not open any more")


async def lock_mentor(db: AsyncSession, mentor_id: uuid.UUID) -> MentorProfile | None:
    """Changes to one mentor's calendar happen one at a time."""
    return await db.scalar(
        select(MentorProfile).where(MentorProfile.id == mentor_id).with_for_update()
    )
