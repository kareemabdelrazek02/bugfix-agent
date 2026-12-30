from datetime import date, datetime

from log_search import Entry, search

LOGIN = Entry(datetime(2026, 3, 1, 9, 30), "login anna")
LOGOUT = Entry(datetime(2026, 3, 2, 17, 0), "logout anna")
LATER = Entry(datetime(2026, 3, 9, 8, 0), "login anna")


def test_finds_entries_in_the_period():
    entries = [LOGIN, LOGOUT, LATER]
    assert search(entries, "anna", date(2026, 3, 1), date(2026, 3, 5)) == [LOGIN, LOGOUT]


def test_finds_only_entries_with_the_text():
    entries = [LOGIN, LOGOUT, LATER]
    assert search(entries, "logout", date(2026, 3, 1), date(2026, 3, 31)) == [LOGOUT]
