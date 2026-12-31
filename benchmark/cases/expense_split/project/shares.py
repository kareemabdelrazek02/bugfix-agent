"""Splits an amount between people. All amounts are in cents."""


def split_equally(amount, people):
    """Return what each person has to pay, as equally as possible."""
    return {person: round(amount / len(people)) for person in people}


def split_by_weight(amount, weights):
    """Return what each person has to pay, in proportion to their weight."""
    total = sum(weights.values())
    return {
        person: round(amount * weight / total) for person, weight in weights.items()
    }
