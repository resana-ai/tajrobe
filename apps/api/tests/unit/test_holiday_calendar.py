"""Unit tests for HolidayCalendar Iranian national holidays and weekend detection."""

import datetime

import jdatetime
from tajrobe_api.services.holiday_calendar import HolidayCalendar


def test_nowruz_solar_holiday_detection():
    """Verify 1st through 4th Farvardin (Nowruz) are recognized as official holidays."""
    # 1 Farvardin 1405 = 2026-03-21
    gregorian_nowruz = jdatetime.date(1405, 1, 1).togregorian()
    assert HolidayCalendar.is_holiday(gregorian_nowruz) is True
    name = HolidayCalendar.get_holiday_name(gregorian_nowruz)
    assert name is not None
    assert "نوروز" in name

    # 13 Farvardin 1405 (Sizdah Bedar / Nature Day)
    gregorian_sizdah = jdatetime.date(1405, 1, 13).togregorian()
    assert HolidayCalendar.is_holiday(gregorian_sizdah) is True
    assert "طبیعت" in HolidayCalendar.get_holiday_name(gregorian_sizdah)


def test_fixed_national_holidays():
    """Verify 22 Bahman (Revolution Day) and 29 Esfand (Oil Nationalization)."""
    bahman_22 = jdatetime.date(1405, 11, 22).togregorian()
    assert HolidayCalendar.is_holiday(bahman_22) is True
    assert "انقلاب" in HolidayCalendar.get_holiday_name(bahman_22)

    esfand_29 = jdatetime.date(1405, 12, 29).togregorian()
    assert HolidayCalendar.is_holiday(esfand_29) is True
    assert "نفت" in HolidayCalendar.get_holiday_name(esfand_29)


def test_lunar_holidays_1405():
    """Verify lunar-calculated national holidays seeded for 1405 (e.g. Ashura, Eid al-Fitr)."""
    # 1405/01/31 is Eid al-Fitr in 1405
    eid_fitr = jdatetime.date(1405, 1, 31).togregorian()
    assert HolidayCalendar.is_holiday(eid_fitr) is True
    assert "فطر" in HolidayCalendar.get_holiday_name(eid_fitr)

    # 1405/05/05 is Ashura
    ashura = jdatetime.date(1405, 5, 5).togregorian()
    assert HolidayCalendar.is_holiday(ashura) is True
    assert "عاشورا" in HolidayCalendar.get_holiday_name(ashura)


def test_iranian_weekend_friday_detection():
    """Verify Friday (Jomeh) is identified as weekend in Iran."""
    # 2026-10-16 is a Friday
    friday = datetime.date(2026, 10, 16)
    assert HolidayCalendar.is_iranian_weekend(friday) is True

    # 2026-10-17 is a Saturday (Shanbeh - first working day in Iran)
    saturday = datetime.date(2026, 10, 17)
    assert HolidayCalendar.is_iranian_weekend(saturday) is False


def test_get_day_info_structure():
    """Verify get_day_info returns comprehensive metadata including Jalali date and blocked flag."""
    nowruz_day = jdatetime.date(1405, 1, 1).togregorian()
    info = HolidayCalendar.get_day_info(nowruz_day)
    assert info["is_holiday"] is True
    assert info["is_blocked_by_default"] is True
    assert info["jalali_date"] == "1405/01/01"
    assert info["holiday_name"] is not None
