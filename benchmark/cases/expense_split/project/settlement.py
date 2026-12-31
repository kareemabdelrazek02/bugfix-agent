"""Suggests who should pay whom, so that nobody owes anything anymore."""


def suggest_payments(balances):
    """Return payments as (sender, receiver, amount)."""
    debts = [[person, -cents] for person, cents in balances.items() if cents < 0]
    claims = [[person, cents] for person, cents in balances.items() if cents > 0]
    payments = []
    while debts and claims:
        amount = min(debts[0][1], claims[0][1])
        payments.append((debts[0][0], claims[0][0], amount))
        for entries in (debts, claims):
            entries[0][1] -= amount
            if entries[0][1] == 0:
                entries.pop(0)
    return payments
