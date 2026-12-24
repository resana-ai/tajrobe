"""Unit tests for dual-timezone UTC conversion across daylight saving boundaries."""

import datetime

from tajrobe_api.services.availability_engine import (
    convert_local_to_utc,
    convert_utc_to_viewer_tz,
    gregorian_to_iranian_day_of_week,
)


def test_iranian_day_of_week_mapping():
    """Verify Shanbeh (Saturday)=0 through Jomeh (Friday)=6 correctly maps from Gregorian dates."""
    # 2026-10-10 is a Saturday (Shanbeh)
    saturday = datetime.date(2026, 10, 10)
    assert saturday.weekday() == 5  # Gregorian Saturday
    assert gregorian_to_iranian_day_of_week(saturday) == 0  # Shanbeh

    # 2026-10-11 is a Sunday (Yekshanbeh)
    sunday = datetime.date(2026, 10, 11)
    assert gregorian_to_iranian_day_of_week(sunday) == 1

    # 2026-10-15 is a Thursday (Panjshanbeh)
    thursday = datetime.date(2026, 10, 15)
    assert gregorian_to_iranian_day_of_week(thursday) == 5

    # 2026-10-16 is a Friday (Jomeh)
    friday = datetime.date(2026, 10, 16)
    assert gregorian_to_iranian_day_of_week(friday) == 6


def test_berlin_dst_summer_vs_winter_conversion():
    """Verify Europe/Berlin converts to UTC with CEST (UTC+2) in summer and CET (UTC+1) in winter."""
    # Summer (July 15): CEST is UTC+2 -> 14:00 Berlin is 12:00 UTC
    summer_date = datetime.date(2026, 7, 15)
    summer_utc = convert_local_to_utc(summer_date, "14:00", "Europe/Berlin")
    assert summer_utc.hour == 12
    assert summer_utc.minute == 0
    assert summer_utc.tzinfo == datetime.UTC

    # Winter (January 15): CET is UTC+1 -> 14:00 Berlin is 13:00 UTC
    winter_date = datetime.date(2026, 1, 15)
    winter_utc = convert_local_to_utc(winter_date, "14:00", "Europe/Berlin")
    assert winter_utc.hour == 13
    assert winter_utc.minute == 0
    assert winter_utc.tzinfo == datetime.UTC


def test_tehran_fixed_offset_conversion():
    """Verify Asia/Tehran local time maps to UTC+3:30 (Iran abolished DST)."""
    # 15:30 in Tehran is 12:00 UTC
    tehran_date = datetime.date(2026, 10, 14)
    utc_dt = convert_local_to_utc(tehran_date, "15:30", "Asia/Tehran")
    assert utc_dt.hour == 12
    assert utc_dt.minute == 0
    assert utc_dt.tzinfo == datetime.UTC


def test_convert_utc_to_viewer_tz_jalali_formatting():
    """Verify UTC datetime translates to viewer timezone with formatted local time and Jalali date."""
    # 12:00 UTC on 2026-10-14 -> 15:30 Tehran time on 1405-07-22
    utc_dt = datetime.datetime(2026, 10, 14, 12, 0, tzinfo=datetime.UTC)
    viewer_dt, time_str, jalali_date = convert_utc_to_viewer_tz(utc_dt, "Asia/Tehran")

    assert time_str == "15:30"
    assert jalali_date == "1405/07/22"
    assert viewer_dt.hour == 15
    assert viewer_dt.minute == 30
