"""A group of people who share expenses. All amounts are in cents."""

from shares import split_by_weight, split_equally


class Group:
    def __init__(self, people):
        # Positive if the person gets money back, negative if they owe money.
        self.balances = dict.fromkeys(people, 0)

    def add_expense(self, payer, amount, people):
        self._add(payer, amount, split_equally(amount, people))

    def add_weighted_expense(self, payer, amount, weights):
        """Add an expense where, for example, a couple with weight 2 pays double."""
        self._add(payer, amount, split_by_weight(amount, weights))

    def add_payment(self, sender, receiver, amount):
        self.balances[sender] += amount
        self.balances[receiver] -= amount

    def _add(self, payer, amount, shares):
        self.balances[payer] += amount
        for person, share in shares.items():
            self.balances[person] -= share
