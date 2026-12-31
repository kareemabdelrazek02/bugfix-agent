"""Places, cancels and ships orders."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    customer: str
    items: dict
    total: int


class OrderService:
    def __init__(self, inventory, payments, prices):
        self.inventory = inventory
        self.payments = payments
        self.prices = prices
        self.open_orders = []

    def place(self, customer, items):
        """Order items, given as a quantity for each product."""
        reserved = {}
        try:
            for product, quantity in items.items():
                self.inventory.reserve(product, quantity)
                reserved[product] = quantity
            total = sum(self.prices[product] * items[product] for product in items)
            self.payments.charge(customer, total)
        except Exception:
            for product, quantity in reserved.items():
                self.inventory.release(product, quantity)
            raise
        order = Order(customer, dict(items), total)
        self.open_orders.append(order)
        return order

    def cancel(self, order):
        self.open_orders.remove(order)
        for product, quantity in order.items.items():
            self.inventory.release(product, quantity)
        self.payments.refund(order.customer, order.total)

    def ship(self, order):
        self.open_orders.remove(order)
        for product, quantity in order.items.items():
            self.inventory.ship(product, quantity)
