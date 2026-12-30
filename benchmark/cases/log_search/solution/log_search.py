"""Searches log entries."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Entry:
    time: datetime
    message: str


def search(entries, text, first_day, last_day):
    """Return the entries that contain the text, from first_day up to last_day."""
    return [
        entry
        for entry in entries
        if first_day <= entry.time.date() <= last_day and text in entry.message
    ]
