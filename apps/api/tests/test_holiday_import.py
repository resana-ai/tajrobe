"""Synthetic publication only. Never install the test data in the release calendar."""

import hashlib
import json
import runpy
from pathlib import Path

import pytest
from tajrobe_api.services import holiday_calendar as holidays

module = runpy.run_path(str(Path(__file__).parents[3] / "scripts/import_holidays.py"))
reviewed = module["reviewed"]
update = module["update"]
PDF = b"%PDF-1.7\nsynthetic calendar for unit tests only"


@pytest.fixture
def review():
    # Paired labels for checking the reader only. This is not a calendar.
    pairs = [
        ("03-21", "01-01"),
        ("03-22", "01-02"),
        ("03-23", "01-03"),
        ("03-24", "01-04"),
        ("04-01", "01-12"),
        ("04-02", "01-13"),
        ("06-04", "03-14"),
        ("06-05", "03-15"),
        ("02-11", "11-22"),
        ("03-19", "12-29"),
        ("05-05", "02-15"),
    ]
    return {
        "year": 1406,
        "status": "reviewed",
        "region": "IR",
        "review_reference": "test-only",
        "source_sha256": hashlib.sha256(PDF).hexdigest(),
        "source_url": "https://calendar.ut.ac.ir/example-for-test-only.pdf",
        "confirmed_day_count": len(pairs),
        "days": [
            {
                "date": ("2027-" if j < "10" else "2028-") + g,
                "jalali": "1406-" + j,
                "title_fa": "آزمایشی",
            }
            for g, j in pairs
        ],
    }


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("year", 1407),
        ("status", "draft"),
        ("region", "US"),
        ("confirmed_day_count", 10),
        ("source_url", "https://calendar.example/not-reviewed.pdf"),
        ("source_sha256", "1" * 64),
        ("review_reference", ""),
    ],
)
def test_unapproved_year_is_rejected(review, key, value):
    review[key] = value
    with pytest.raises(ValueError):
        reviewed(review, PDF)


def test_duplicate_and_mismatched_days_are_rejected(review):
    review["days"][1]["jalali"] = "1406-01-01"
    with pytest.raises(ValueError):
        reviewed(review, PDF)
    review["days"][1] = review["days"][0].copy()
    with pytest.raises(ValueError):
        reviewed(review, PDF)


def test_import_preview_apply_and_conflict(review, tmp_path):
    copies = (tmp_path / "one.json", tmp_path / "two.json")
    entry = reviewed(review, PDF)
    update(entry, destinations=copies, write=False)
    assert not any(path.exists() for path in copies)
    update(entry, destinations=copies, write=True)
    assert copies[0].read_bytes() == copies[1].read_bytes()
    assert json.loads(copies[0].read_bytes())["1406"] == entry
    change = {**entry, "review_reference": "recheck"}
    with pytest.raises(ValueError):
        update(change, destinations=copies, write=True)
    update(change, destinations=copies, write=True, replace=entry["source_sha256"])
    assert json.loads(copies[1].read_bytes())["1406"] == change


def test_year_coverage_changes_only_when_loaded(review, tmp_path, monkeypatch):
    from datetime import date

    path = tmp_path / "calendar.json"
    day = date(2027, 5, 5)
    monkeypatch.setattr(holidays, "CALENDAR", path)
    holidays.reviewed_calendars.cache_clear()
    try:
        for text in (None, "{", "[]", '{"1406": {"year": 1406}}'):
            if text:
                path.write_text(text)
            holidays.reviewed_calendars.cache_clear()
            assert not holidays.HolidayCalendar.get_day_info(day)["calendar_verified"]
            assert not holidays.HolidayCalendar.is_holiday(day)
            assert holidays.HolidayCalendar.is_holiday(date(2027, 3, 21))
        stale = reviewed(review, PDF)
        stale["confirmed_day_count"] += 1
        path.write_text(json.dumps({"1406": stale}))
        holidays.reviewed_calendars.cache_clear()
        assert not holidays.HolidayCalendar.get_day_info(day)["calendar_verified"]
        path.write_text("{}")
        update(reviewed(review, PDF), destinations=(path,), write=True)
        holidays.reviewed_calendars.cache_clear()
        info = holidays.HolidayCalendar.get_day_info(day)
        assert info["calendar_verified"] and info["is_blocked_by_default"]
        assert info["holiday_name"] == "آزمایشی"
        assert not holidays.HolidayCalendar.get_day_info(date(2028, 5, 5))["calendar_verified"]
    finally:
        holidays.reviewed_calendars.cache_clear()


def test_pending_calendar_for_1406_supports_read_only_review():
    from datetime import date

    root = Path(__file__).parents[3]
    data = json.loads((root / "docs/reference/holidays-IR-1406.candidate.json").read_text())
    assert data["year"] == 1406
    assert data["status"] == "draft"
    dates = module["check_dates"](data)
    assert len(dates) == 27
    assert [day for day in dates if date.fromisoformat(day).weekday() == 4] == [
        "2027-04-02",
        "2027-06-04",
        "2027-08-20",
        "2028-02-11",
    ]
    assert "فطر" in dates["2028-02-28"]
    with pytest.raises(ValueError, match="reviewed"):
        reviewed(data, PDF)


def test_calendar_date_preview_rejects_publication_flags(monkeypatch, capsys):
    import sys

    source = Path(__file__).parents[3] / "docs/reference/holidays-IR-1406.candidate.json"
    for options in (["--write"], ["--replace", "0" * 64], ["any.pdf"]):
        monkeypatch.setattr(
            sys, "argv", ["import_holidays", str(source), "--check-dates", *options]
        )
        with pytest.raises(SystemExit) as error:
            module["main"]()
        assert error.value.code == 2
    monkeypatch.setattr(sys, "argv", ["import_holidays", str(source), "--check-dates"])
    module["main"]()
    output = capsys.readouterr().out
    assert "27 dates" in output
    assert "4 Fridays" in output
    assert "No release files changed" in output


def test_date_preview_fails_on_bad_input(review):
    check = module["check_dates"]
    for changed in ({"region": "EU"}, {"year": True}, {"confirmed_day_count": 12}):
        with pytest.raises(ValueError):
            check({**review, **changed})
    review["days"][0]["jalali"] = "1406-01-02"
    with pytest.raises(ValueError):
        check(review)
