from datetime import date

from daily_report import create_report
from sales_store import SalesStore
from till import read_sales


def report(day, *lines):
    store = SalesStore()
    store.add(read_sales(lines))
    return create_report(store, day)


def test_adds_up_the_sales_of_one_day():
    result = report(
        date(2026, 7, 1),
        "2026-06-30 12:00;900",
        "2026-07-01 10:15;1000",
        "2026-07-01 10:45;250",
        "2026-07-01 15:00;500",
        "2026-07-02 11:00;700",
    )
    assert result.total == 1750
    assert sorted(result.by_hour.values()) == [500, 1250]


def test_a_day_without_sales():
    assert report(date(2026, 7, 1)).total == 0
