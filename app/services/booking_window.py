from datetime import date, timedelta

from app.services.pricing import full_years

BASE_DAYS = 14
DAYS_PER_YEAR = 7
MAX_DAYS = 56


def booking_window_days(affiliation_date: date, today: date) -> int:
    days = BASE_DAYS + DAYS_PER_YEAR * full_years(affiliation_date, today)
    return min(days, MAX_DAYS)


def last_bookable_date(affiliation_date: date, today: date) -> date:
    return today + timedelta(days=booking_window_days(affiliation_date,
                                                      today))
