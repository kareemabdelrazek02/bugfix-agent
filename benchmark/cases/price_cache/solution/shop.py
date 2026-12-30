"""A shop that shows its prices in several currencies."""

from price_cache import PriceCache


class Shop:
    def __init__(self):
        self.euro_prices = {}
        self.rates = {"EUR": 1}
        self.cache = PriceCache()

    def set_rate(self, currency, rate):
        """Set how much one euro is worth in another currency."""
        self.rates[currency] = rate
        self.cache.remove_currency(currency)

    def set_price(self, product, euros):
        self.euro_prices[product] = euros
        self.cache.remove_product(product)

    def get_price(self, product, currency="EUR"):
        price = self.cache.get(product, currency)
        if price is None:
            price = round(self.euro_prices[product] * self.rates[currency], 2)
            self.cache.store(product, currency, price)
        return price
