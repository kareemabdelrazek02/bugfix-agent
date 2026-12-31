"""Charges customers. All amounts are in cents."""


class PaymentRefused(Exception):
    pass


class Payments:
    def __init__(self, credit):
        self.credit = dict(credit)

    def charge(self, customer, amount):
        if amount > self.credit.get(customer, 0):
            raise PaymentRefused(customer)
        self.credit[customer] -= amount

    def refund(self, customer, amount):
        self.credit[customer] += amount
