"""When a reminder is due, and what a calendar line may hold."""

from datetime import UTC, datetime, timedelta

import pytest
from tajrobe_api.services.calendar_feed import Entry, calendar, escape_ics_text, fold
from tajrobe_api.services.reminders import due

START = datetime(2026, 12, 25, 12, tzinfo=UTC)
LONG_AGO = START - timedelta(days=5)


@pytest.mark.parametrize(
    ("before", "made_before", "sent", "expected"),
    [
        (timedelta(hours=30), timedelta(days=5), [], None),
        (timedelta(hours=24), timedelta(days=5), [], "day"),
        (timedelta(hours=20), timedelta(days=5), ["day"], None),
        (timedelta(hours=20), timedelta(hours=21), [], None),  # booked for tomorrow a moment ago
        (timedelta(hours=2), timedelta(days=5), [], None),  # too late for "a day before"
        (timedelta(minutes=59), timedelta(days=5), ["day"], "hour"),
        (timedelta(minutes=30), timedelta(days=5), ["day", "hour"], None),
        (timedelta(minutes=30), timedelta(minutes=40), [], None),
        (timedelta(0), timedelta(days=5), [], None),
        (timedelta(hours=-1), timedelta(days=5), [], None),
    ],
)
def test_which_reminder_is_due(before, made_before, sent, expected):
    assert due(START, START - made_before, sent, START - before) == expected


def test_text_cannot_start_a_calendar_line_of_its_own():
    text = "هدف\r\nEND:VEVENT\rATTENDEE:x\x00; a, b\\"
    assert escape_ics_text(text) == "هدف\\nEND:VEVENT\\nATTENDEE:x\\; a\\, b\\\\"
    entry = Entry("1", START, START + timedelta(hours=1), "t\r\nEND:VCALENDAR", text, "/sessions/1")
    lines = calendar("x\r\ny", [entry]).split("\r\n")
    assert [line for line in lines if line.startswith("END:")] == ["END:VEVENT", "END:VCALENDAR"]


def test_long_lines_are_folded_by_bytes_and_read_back_whole():
    line = "DESCRIPTION:" + "جلسهٔ مشاوره " * 30
    folded = fold(line)
    assert all(len(part.encode()) <= 75 for part in folded.split("\r\n"))
    assert folded.replace("\r\n ", "") == line
