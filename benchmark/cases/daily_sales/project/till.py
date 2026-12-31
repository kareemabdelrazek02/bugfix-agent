"""Reads the sales that the till in the shop exports."""

from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from settings import TIME_ZONE


@dataclass(frozen=True)
class Sale:
    time: datetime
    cents: int


def read_sales(lines):
    """Read lines such as "2026-07-01 14:30;1250", with the time on the shop's clock."""
    sales = []
    for line in lines:
        time, cents = line.split(";")
        local_time = datetime.fromisoformat(time).replace(tzinfo=ZoneInfo(TIME_ZONE))
        sales.append(Sale(local_time, int(cents)))
    return sales
