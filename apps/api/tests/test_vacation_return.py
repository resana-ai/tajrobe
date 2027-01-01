"""A return date is a calendar day even when its midnight is stored in UTC."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from conftest import mentor, slots
from tajrobe_api.services import availability_engine

PROFILE = "/v1/mentors/me"
BACK = "2027-12-31T20:30:00+00:00"  # January 1, 2028, 00:00 in Tehran
OPENINGS = ["2027-12-31T06:30:00+00:00", "2028-01-01T06:30:00+00:00"]


@pytest.fixture
async def opening_days(db, monkeypatch):
    # Freeze only the slot calculation. Authentication and persistence use their normal clocks.
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2027, 12, 30, 9, tzinfo=UTC).astimezone(tz)

    clock = SimpleNamespace(datetime=Clock, UTC=UTC, timedelta=timedelta)
    monkeypatch.setattr(availability_engine, "datetime", clock)
    profile = await mentor("PUT", PROFILE, {"timezone": "Asia/Tehran"})
    # Open exactly one hour either side of the year boundary, including the Friday.
    exceptions = [
        {
            "exception_date": day,
            "is_available": True,
            "start_time_local": "10:00",
            "end_time_local": "11:00",
        }
        for day in ("2027-12-31", "2028-01-01")
    ]
    await mentor("PUT", f"{PROFILE}/availability", {"rules": [], "exceptions": exceptions})
    assert await slots(profile["id"]) == OPENINGS
    return profile["id"]


async def test_vacation_does_not_reopen_the_day_before_the_chosen_date(opening_days):
    await mentor("PUT", PROFILE, {"vacation_mode": True, "vacation_return_date": BACK})
    assert await slots(opening_days) == [OPENINGS[1]]


async def test_clear_return_date_keeps_mentor_away_until_they_switch_it_off(opening_days):
    await mentor("PUT", PROFILE, {"vacation_mode": True, "vacation_return_date": BACK})
    await mentor("PUT", PROFILE, {"headline": "Journal editor"})
    kept = await mentor("GET", PROFILE)
    assert datetime.fromisoformat(kept["vacation_return_date"]) == datetime.fromisoformat(BACK)
    await mentor("PUT", PROFILE, {"vacation_mode": True, "vacation_return_date": None})
    away = await mentor("GET", PROFILE)
    assert away["vacation_mode"] and away["vacation_return_date"] is None
    assert await slots(opening_days) == []
    await mentor("PUT", PROFILE, {"vacation_mode": False})
    assert await slots(opening_days) == OPENINGS
