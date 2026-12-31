"""The shop as customers see it."""

from inventory import Inventory, OutOfStock
from orders import OrderService
from payments import PaymentRefused, Payments


class Storefront:
    def __init__(self, stock, prices, credit):
        self.inventory = Inventory(stock)
        self.orders = OrderService(self.inventory, Payments(credit), prices)

    def status(self, product):
        return "in stock" if self.inventory.available(product) > 0 else "sold out"

    def buy(self, customer, items):
        """Try to order the items and return a message for the customer."""
        try:
            self.orders.place(customer, items)
        except OutOfStock as error:
            return f"Sorry, there is not enough of this product: {error}"
        except PaymentRefused:
            return "Sorry, your payment was refused."
        return "Thank you for your order!"
