"""Counts the products in the warehouse."""


class OutOfStock(Exception):
    pass


class Inventory:
    def __init__(self, on_shelf):
        self.on_shelf = dict(on_shelf)
        self.reserved = {}

    def available(self, product):
        return self.on_shelf.get(product, 0) - self.reserved.get(product, 0)

    def reserve(self, product, quantity):
        """Hold items for an order until it is shipped."""
        if quantity > self.available(product):
            raise OutOfStock(product)
        self.reserved[product] = self.reserved.get(product, 0) + quantity

    def release(self, product, quantity):
        self.reserved[product] = self.reserved.get(product, 0) - quantity

    def ship(self, product, quantity):
        self.release(product, quantity)
        self.on_shelf[product] -= quantity
