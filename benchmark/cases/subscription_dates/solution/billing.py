"""Payment dates of monthly subscriptions."""

from calendar import monthrange


def add_months(day, months):
    """Return the same day in a later month, or that month's last day if shorter."""
    years, month_index = divmod(day.month - 1 + months, 12)
    year, month = day.year + years, month_index + 1
    last_day = monthrange(year, month)[1]
    return day.replace(year=year, month=month, day=min(day.day, last_day))


def payment_dates(start, count):
    """Return the first payment dates. The first payment is due on the start date."""
    return [add_months(start, months) for months in range(count)]
