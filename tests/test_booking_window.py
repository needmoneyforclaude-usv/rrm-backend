from datetime import date

from app.api.services.booking_window_service import (booking_window_days,
                                                    last_bookable_date)

TODAY = date(2026, 12, 18)


def test_new_member_books_two_weeks_ahead():
    assert booking_window_days(date(2026, 10, 1), TODAY) == 14


def test_each_full_year_adds_a_week():
    assert booking_window_days(date(2025, 12, 18), TODAY) == 21
    assert booking_window_days(date(2023, 12, 19), TODAY) == 28


def test_window_is_capped():
    assert booking_window_days(date(2010, 1, 1), TODAY) == 56


def test_last_bookable_date():
    assert last_bookable_date(date(2026, 10, 1), TODAY) == date(2027, 1, 1)
