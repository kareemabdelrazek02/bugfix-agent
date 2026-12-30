"""Payment dates of monthly subscriptions."""


def add_month(day):
    if day.month == 12:
        return day.replace(year=day.year + 1, month=1)
    return day.replace(month=day.month + 1)


def payment_dates(start, count):
    """Return the first payment dates. The first payment is due on the start date."""
    dates = []
    current = start
    for _ in range(count):
        dates.append(current)
        current = add_month(current)
    return dates
