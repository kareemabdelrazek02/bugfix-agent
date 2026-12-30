from datetime import date

from billing import payment_dates


def test_payments_are_one_month_apart():
    assert payment_dates(date(2026, 3, 15), 3) == [
        date(2026, 3, 15),
        date(2026, 4, 15),
        date(2026, 5, 15),
    ]


def test_payments_continue_in_the_next_year():
    assert payment_dates(date(2026, 12, 1), 2) == [date(2026, 12, 1), date(2027, 1, 1)]
