from datetime import date

from billing import payment_dates


def test_a_short_month_uses_its_last_day_and_later_months_the_start_day():
    assert payment_dates(date(2026, 1, 31), 5) == [
        date(2026, 1, 31),
        date(2026, 2, 28),
        date(2026, 3, 31),
        date(2026, 4, 30),
        date(2026, 5, 31),
    ]


def test_leap_year():
    assert payment_dates(date(2028, 1, 30), 3) == [
        date(2028, 1, 30),
        date(2028, 2, 29),
        date(2028, 3, 30),
    ]


def test_short_month_in_the_next_year():
    assert payment_dates(date(2026, 11, 30), 5) == [
        date(2026, 11, 30),
        date(2026, 12, 30),
        date(2027, 1, 30),
        date(2027, 2, 28),
        date(2027, 3, 30),
    ]


def test_more_than_one_year():
    dates = payment_dates(date(2026, 1, 31), 26)
    assert dates[12] == date(2027, 1, 31)
    assert dates[25] == date(2028, 2, 29)


def test_no_payments():
    assert payment_dates(date(2026, 1, 31), 0) == []
