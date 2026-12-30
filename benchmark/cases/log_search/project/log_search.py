"""Searches log entries."""

from dataclasses import dataclass
from datetime import datetime, time


@dataclass(frozen=True)
class Entry:
    time: datetime
    message: str


def search(entries, text, first_day, last_day):
    """Return the entries that contain the text, from first_day up to last_day."""
    start = datetime.combine(first_day, time())
    end = datetime.combine(last_day, time())
    return [
        entry for entry in entries if start <= entry.time <= end and text in entry.message
    ]
