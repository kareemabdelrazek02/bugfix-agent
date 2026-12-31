"""Creates the report that the shop compares with its cash."""

from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta


@dataclass(frozen=True)
class DailyReport:
    total: int
    # The cents earned in each hour of the day, for example {14: 1250}.
    by_hour: dict


def create_report(store, day):
    start = datetime.combine(day, time(), UTC)
    by_hour = {}
    for sale in store.between(start, start + timedelta(days=1)):
        hour = sale.time.hour
        by_hour[hour] = by_hour.get(hour, 0) + sale.cents
    return DailyReport(sum(by_hour.values()), by_hour)
