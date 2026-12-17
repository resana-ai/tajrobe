"""Calendar feeds (iCalendar) that Google Calendar, Outlook and phones can subscribe to."""

from __future__ import annotations

import datetime
import hashlib
import hmac
import uuid
from dataclasses import dataclass
from urllib.parse import urlencode

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from tajrobe_api.config import settings
from tajrobe_api.models.booking import SessionBooking
from tajrobe_api.models.mentor import MentorProfile
from tajrobe_api.models.office_hour import OfficeHour, OfficeHourSeat

SHOWN = ("confirmed", "in_progress", "completed", "settled")


def generate_calendar_token(mentor_id: uuid.UUID) -> str:
    """Generate a tamper-proof HMAC subscription token for mentor calendar feed."""
    key = settings.calendar_feed_secret.encode("utf-8")
    msg = f"ics-feed:{mentor_id}".encode()
    return hmac.new(key, msg, hashlib.sha256).hexdigest()[:32]


def verify_calendar_token(mentor_id: uuid.UUID, token: str) -> bool:
    """False for everyone while no secret is configured."""
    if not settings.calendar_feed_secret:
        return False
    expected = generate_calendar_token(mentor_id)
    return hmac.compare_digest(expected, token)


def person_token(user_id: str) -> str:
    """The key to one person's own calendar link."""
    key = settings.calendar_feed_secret.encode()
    return hmac.new(key, f"ics-person:{user_id}".encode(), hashlib.sha256).hexdigest()[:40]


def person_feed_url(user_id: str) -> str | None:
    """A private link for calendar apps, which cannot sign in. None until a feed secret is set."""
    if not settings.calendar_feed_secret:
        return None
    query = urlencode({"person": user_id, "token": person_token(user_id)})
    return f"{settings.api_public_url.rstrip('/')}/v1/calendar.ics?{query}"


def is_person_token(user_id: str, token: str) -> bool:
    return bool(settings.calendar_feed_secret) and hmac.compare_digest(
        person_token(user_id).encode(), token.encode()
    )


def format_ics_datetime(dt: datetime.datetime) -> str:
    """UTC in iCalendar's basic format: YYYYMMDDTHHMMSSZ."""
    return (
        (dt if dt.tzinfo else dt.replace(tzinfo=datetime.UTC))
        .astimezone(datetime.UTC)
        .strftime("%Y%m%dT%H%M%SZ")
    )


def escape_ics_text(text: str) -> str:
    """Escape what has a meaning in iCalendar; no control character may start a line of its own."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(c for c in text if c == "\n" or (ord(c) >= 32 and ord(c) != 127))
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line: str) -> str:
    """RFC 5545 lines have at most 75 bytes; a continued line starts with a space."""
    parts, current, size = [], "", 0
    for char in line:
        width = len(char.encode())
        if size + width > 75:
            parts.append(current)
            current, size = " ", 1
        current, size = current + char, size + width
    return "\r\n".join([*parts, current])


@dataclass(frozen=True)
class Entry:
    uid: str
    start: datetime.datetime
    end: datetime.datetime
    title: str
    text: str
    path: str


def calendar(name: str, entries: list[Entry]) -> str:
    now = format_ics_datetime(datetime.datetime.now(datetime.UTC))
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Resana Tajrobe//Sessions//FA",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{escape_ics_text(name)}",
        "X-WR-TIMEZONE:Asia/Tehran",
        "REFRESH-INTERVAL;VALUE=DURATION:PT1H",
    ]
    for entry in entries:
        # joining from the page is what records attendance, so the room's own address stays out
        page = f"{settings.public_url.rstrip('/')}{entry.path}"
        lines += [
            "BEGIN:VEVENT",
            f"UID:tajrobe-{entry.uid}@resana.ai",
            f"DTSTAMP:{now}",
            f"DTSTART:{format_ics_datetime(entry.start)}",
            f"DTEND:{format_ics_datetime(entry.end)}",
            f"SUMMARY:{escape_ics_text(entry.title)}",
            f"DESCRIPTION:{escape_ics_text(f'{entry.text}\nورود از صفحهٔ جلسه: {page}'.strip())}",
            f"URL:{page}",
            "STATUS:CONFIRMED",
            "END:VEVENT",
        ]
    return "\r\n".join(fold(line) for line in [*lines, "END:VCALENDAR"]) + "\r\n"


class CalendarFeedService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _hosted(self, mentor: MentorProfile) -> list[Entry]:
        rows = await self.db.scalars(
            select(SessionBooking)
            .where(SessionBooking.mentor_id == mentor.id, SessionBooking.status.in_(SHOWN))
            .order_by(SessionBooking.start_time_utc)
        )
        groups = await self.db.scalars(
            select(OfficeHour).where(
                OfficeHour.mentor_id == mentor.id, OfficeHour.status.in_(["scheduled", "completed"])
            )
        )
        return [
            *(
                Entry(
                    str(b.id),
                    b.start_time_utc,
                    b.end_time_utc,
                    # Calendar apps may mirror a subscription on a shared device.
                    # The learner's goal and booking code belong on the session page.
                    "جلسهٔ مشاوره در تجربه",
                    "",
                    f"/sessions/{b.id}",
                )
                for b in rows.all()
            ),
            *(self._group(g) for g in groups.all()),
        ]

    @staticmethod
    def _group(group: OfficeHour) -> Entry:
        return Entry(
            str(group.id),
            group.start_time_utc,
            group.end_time_utc,
            f"جلسهٔ گروهی: {group.topic}",
            "",
            f"/office-hours/{group.id}",
        )

    async def generate_ics_feed(self, mentor: MentorProfile) -> str:
        return calendar(f"جلسات مشاوره تجربه - {mentor.display_name}", await self._hosted(mentor))

    async def person(self, user_id: str) -> str:
        """Everything this person takes part in, on either side."""
        rows = await self.db.execute(
            select(SessionBooking, MentorProfile.display_name)
            .join(MentorProfile, MentorProfile.id == SessionBooking.mentor_id)
            .where(SessionBooking.mentee_id == user_id, SessionBooking.status.in_(SHOWN))
            .order_by(SessionBooking.start_time_utc)
        )
        seats = await self.db.scalars(
            select(OfficeHour)
            .join(OfficeHourSeat, OfficeHourSeat.office_hour_id == OfficeHour.id)
            .where(OfficeHourSeat.user_id == user_id, OfficeHourSeat.status == "registered")
            .where(OfficeHour.status.in_(["scheduled", "completed"]))
        )
        entries = [
            Entry(
                str(b.id),
                b.start_time_utc,
                b.end_time_utc,
                f"جلسهٔ تجربه با {name}",
                "",
                f"/sessions/{b.id}",
            )
            for b, name in rows.all()
        ]
        entries += [self._group(g) for g in seats.all()]
        mentor = await self.db.scalar(select(MentorProfile).where(MentorProfile.user_id == user_id))
        if mentor is not None:
            entries += await self._hosted(mentor)
        return calendar("جلسه‌های من در تجربه", entries)
