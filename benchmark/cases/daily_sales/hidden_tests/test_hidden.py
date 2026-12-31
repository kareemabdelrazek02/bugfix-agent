from datetime import date

import pytest

from daily_report import create_report
from sales_store import SalesStore
from till import read_sales


def report(day, *lines):
    store = SalesStore()
    store.add(read_sales(lines))
    return create_report(store, day)


@pytest.mark.parametrize("day", [date(2026, 7, 1), date(2026, 12, 1)])
def test_a_day_goes_from_midnight_to_midnight_on_the_shops_clock(day):
    before, after = day.replace(day=2), day.replace(day=3)
    lines = [
        f"{day} 23:59;1",
        f"{before} 00:00;20",
        f"{before} 19:30;300",
        f"{before} 23:59;4000",
        f"{after} 00:00;50000",
    ]
    assert report(before, *lines).total == 4320


@pytest.mark.parametrize("day", [date(2026, 3, 8), date(2026, 11, 1)])
def test_days_on_which_the_clocks_change(day):
    lines = [f"{day} 00:15;1", f"{day} 12:00;20", f"{day} 23:45;300"]
    assert report(day, *lines).total == 321
    assert report(date(2026, day.month, day.day + 1), *lines).total == 0


@pytest.mark.parametrize("day", [date(2026, 7, 1), date(2026, 12, 1)])
def test_hours_are_those_of_the_shops_clock(day):
    result = report(day, f"{day} 09:10;100", f"{day} 09:50;50", f"{day} 21:30;7")
    assert result.by_hour == {9: 150, 21: 7}
