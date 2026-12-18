"""Iranian official national holiday calendar service for Tajrobe."""

from __future__ import annotations

import datetime
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, ClassVar

import jdatetime

CALENDAR = Path(__file__).parents[1] / "data" / "confirmed-holidays.json"


@lru_cache(maxsize=1)
def reviewed_calendars() -> dict[int, dict[str, str]]:
    """Read the release artifact once. Missing years retain normal scheduling rules."""
    try:
        resource = json.loads(CALENDAR.read_text(encoding="utf-8"))
    except (OSError, ValueError) as _error:
        return {}
    result: dict[int, dict[str, str]] = {}
    if not isinstance(resource, dict):
        return result
    for key, item in resource.items():
        if (
            not isinstance(item, dict)
            or type(item.get("year")) is not int
            or str(item["year"]) != key
        ):
            continue
        dates = item.get("dates")
        if not (
            re.fullmatch("[a-f0-9]{64}", str(item.get("source_sha256", "")))
            and item.get("review_reference")
            and isinstance(dates, dict)
            and 1400 <= item["year"] <= 1499
            and type(item.get("confirmed_day_count")) is int
            and len(dates) == item["confirmed_day_count"] > 10
            and all(isinstance(title, str) and title.strip() for title in dates.values())
        ):
            continue
        try:
            if all(
                datetime.date.fromisoformat(day).isoformat() == day
                and jdatetime.date.fromgregorian(date=datetime.date.fromisoformat(day)).year
                == item["year"]
                for day in dates
            ):
                result[item["year"]] = dates
        except (OverflowError, ValueError) as _error:
            continue
    return result


class HolidayCalendar:
    """Service detecting Iranian official national holidays and weekend boundaries."""

    # Fixed Solar Hijri holidays (month, day): Name
    FIXED_SOLAR_HOLIDAYS: ClassVar[dict[tuple[int, int], str]] = {
        (1, 1): "جشن نوروز / سال نو (Nowruz Day 1)",
        (1, 2): "جشن نوروز (Nowruz Day 2)",
        (1, 3): "جشن نوروز (Nowruz Day 3)",
        (1, 4): "جشن نوروز (Nowruz Day 4)",
        (1, 12): "روز جمهوری اسلامی (Islamic Republic Day)",
        (1, 13): "روز طبیعت / سیزده‌بدر (Nature Day)",
        (3, 14): "رحلت امام خمینی (Demise of Imam Khomeini)",
        (3, 15): "قیام ۱۵ خرداد (Khordad 15 Uprising)",
        (11, 22): "پیروزی انقلاب اسلامی (Revolution Day)",
        (12, 29): "روز ملی شدن صنعت نفت (Oil Industry Nationalization Day)",
    }

    # Lunar-dependent holidays pre-seeded for 1405 SH (year, month, day): Name
    LUNAR_HOLIDAYS_1405: ClassVar[dict[tuple[int, int, int], str]] = {
        (1405, 1, 31): "عید سعید فطر (Eid al-Fitr Day 1)",
        (1405, 2, 1): "تعطیلی عید فطر (Eid al-Fitr Day 2)",
        (1405, 2, 23): "شهادت امام جعفر صادق (ع) (Martyrdom of Imam Sadiq)",
        (1405, 4, 6): "عید سعید قربان (Eid al-Adha)",
        (1405, 4, 15): "عید سعید غدیر خم (Eid al-Ghadir)",
        (1405, 5, 4): "تاسوعای حسینی (Tasu'a)",
        (1405, 5, 5): "عاشورای حسینی (Ashura)",
        (1405, 6, 14): "اربعین حسینی (Arbaeen)",
        (1405, 6, 22): "رحلت پیامبر اکرم (ص) و شهادت امام حسن (ع)",
        (1405, 6, 24): "شهادت امام رضا (ع) (Martyrdom of Imam Reza)",
        (1405, 7, 3): "شهادت امام حسن عسکری (ع)",
        (1405, 7, 12): "میلاد رسول اکرم (ص) و امام جعفر صادق (ع)",
        (1405, 8, 23): "شهادت حضرت فاطمه زهرا (س) (Martyrdom of Hazrat Fatima)",
        (1405, 10, 24): "ولادت امام علی (ع) / روز پدر (Birthday of Imam Ali)",
        (1405, 11, 8): "مبعث حضرت رسول اکرم (ص) (Mab'ath)",
        (1405, 11, 25): "ولادت حضرت قائم (عج) / نیمه شعبان (Mid-Shaban)",
        (1405, 12, 19): "شهادت حضرت علی (ع) (Martyrdom of Imam Ali)",
    }

    @classmethod
    def to_jalali_date(cls, dt: datetime.date | datetime.datetime) -> jdatetime.date:
        """Convert standard Gregorian date/datetime to Jalali date."""
        if isinstance(dt, datetime.datetime):
            dt = dt.date()
        if isinstance(dt, jdatetime.date):
            return dt
        return jdatetime.date.fromgregorian(date=dt)

    @classmethod
    def is_holiday(cls, dt: datetime.date | datetime.datetime) -> bool:
        """Check if date is an official Iranian national holiday."""
        return cls.get_holiday_name(dt) is not None

    @classmethod
    def get_holiday_name(cls, dt: datetime.date | datetime.datetime) -> str | None:
        """Return the official holiday title if the date is a national holiday, else None."""
        j_dt = cls.to_jalali_date(dt)
        # A reviewed annual release replaces the entire year's legacy defaults.
        annual = reviewed_calendars().get(j_dt.year)
        if annual is not None:
            return annual.get(j_dt.togregorian().isoformat())

        # 1. Check fixed solar holidays
        solar_key = (j_dt.month, j_dt.day)
        if solar_key in cls.FIXED_SOLAR_HOLIDAYS:
            return cls.FIXED_SOLAR_HOLIDAYS[solar_key]

        # 2. Check year-specific lunar holidays
        lunar_key = (j_dt.year, j_dt.month, j_dt.day)
        if lunar_key in cls.LUNAR_HOLIDAYS_1405:
            return cls.LUNAR_HOLIDAYS_1405[lunar_key]

        return None

    @classmethod
    def is_iranian_weekend(cls, dt: datetime.date | datetime.datetime) -> bool:
        """Check if date is an Iranian official weekend day (Friday / Jomeh).

        In Gregorian calendar: Friday is weekday() == 4.
        In jdatetime: Friday is weekday() == 6.
        """
        if isinstance(dt, datetime.datetime):
            dt = dt.date()
        return dt.weekday() == (6 if isinstance(dt, jdatetime.date) else 4)

    @classmethod
    def get_day_info(cls, dt: datetime.date | datetime.datetime) -> dict[str, Any]:
        """Get complete temporal metadata for a date."""
        j_dt = cls.to_jalali_date(dt)
        holiday_name = cls.get_holiday_name(dt)
        is_friday = cls.is_iranian_weekend(dt)

        return {
            "gregorian_date": j_dt.togregorian().isoformat(),
            "jalali_date": f"{j_dt.year:04d}/{j_dt.month:02d}/{j_dt.day:02d}",
            "calendar_verified": j_dt.year in reviewed_calendars(),
            "is_holiday": holiday_name is not None,
            "holiday_name": holiday_name,
            "is_weekend": is_friday,
            "is_blocked_by_default": (holiday_name is not None) or is_friday,
        }
