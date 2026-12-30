"""Remembers calculated prices."""


class PriceCache:
    def __init__(self):
        self.prices = {}

    def get(self, product, currency):
        return self.prices.get((product, currency))

    def store(self, product, currency, price):
        self.prices[product, currency] = price

    def remove_product(self, product):
        self.prices = {key: p for key, p in self.prices.items() if key[0] != product}

    def remove_currency(self, currency):
        self.prices = {key: p for key, p in self.prices.items() if key[1] != currency}
