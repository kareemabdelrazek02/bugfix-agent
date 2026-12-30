"""Remembers calculated prices."""


class PriceCache:
    def __init__(self):
        self.prices = {}

    def get(self, product, currency):
        return self.prices.get((product, currency))

    def store(self, product, currency, price):
        self.prices[product, currency] = price

    def remove(self, product, currency="EUR"):
        self.prices.pop((product, currency), None)
