"""Splits an amount between people. All amounts are in cents."""


def split_equally(amount, people):
    """Return what each person has to pay, as equally as possible."""
    return split_by_weight(amount, dict.fromkeys(people, 1))


def split_by_weight(amount, weights):
    """Return what each person has to pay, in proportion to their weight."""
    total = sum(weights.values())
    shares = {}
    weight_so_far = 0
    paid_so_far = 0
    for person, weight in weights.items():
        weight_so_far += weight
        # Rounding the running total makes the shares add up to the whole amount.
        paid = amount * weight_so_far // total
        shares[person] = paid - paid_so_far
        paid_so_far = paid
    return shares
