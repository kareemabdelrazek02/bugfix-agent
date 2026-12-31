"""Keeps the sales of all days."""

from dataclasses import replace
from datetime import UTC


class SalesStore:
    def __init__(self):
        self.sales = []

    def add(self, sales):
        for sale in sales:
            self.sales.append(replace(sale, time=sale.time.astimezone(UTC)))

    def between(self, start, end):
        """Return the sales from start up to, but not including, end."""
        return [sale for sale in self.sales if start <= sale.time < end]
