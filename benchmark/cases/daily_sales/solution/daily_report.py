"""Creates the report that the shop compares with its cash."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from settings import TIME_ZONE


@dataclass(frozen=True)
class DailyReport:
    total: int
    # The cents earned in each hour of the day, for example {14: 1250}.
    by_hour: dict


def create_report(store, day):
    zone = ZoneInfo(TIME_ZONE)
    start = datetime.combine(day, time(), zone)
    end = datetime.combine(day + timedelta(days=1), time(), zone)
    by_hour = {}
    for sale in store.between(start, end):
        hour = sale.time.astimezone(zone).hour
        by_hour[hour] = by_hour.get(hour, 0) + sale.cents
    return DailyReport(sum(by_hour.values()), by_hour)
