from datetime import date, datetime

import pytest

from log_search import Entry, search


def is_found(moment, first_day, last_day):
    entry = Entry(moment, "login anna")
    return search([entry], "anna", first_day, last_day) == [entry]


@pytest.mark.parametrize(
    "moment",
    [
        datetime(2026, 3, 1),
        datetime(2026, 3, 3),
        datetime(2026, 3, 3, 14, 5),
        datetime(2026, 3, 3, 23, 59, 59, 999999),
    ],
)
def test_the_first_and_last_day_are_included_completely(moment):
    assert is_found(moment, date(2026, 3, 1), date(2026, 3, 3))


@pytest.mark.parametrize(
    "moment", [datetime(2026, 2, 28, 23, 59, 59), datetime(2026, 3, 4)]
)
def test_other_days_are_not_included(moment):
    assert not is_found(moment, date(2026, 3, 1), date(2026, 3, 3))


def test_a_single_day_can_be_searched():
    day = date(2026, 12, 31)
    assert is_found(datetime(2026, 12, 31, 12, 0), day, day)
    assert not is_found(datetime(2027, 1, 1), day, day)
