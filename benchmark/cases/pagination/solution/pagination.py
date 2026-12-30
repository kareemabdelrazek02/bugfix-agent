"""Splits a list into pages. The first page has number 1."""

import math


class Paginator:
    def __init__(self, items, page_size):
        self.items = items
        self.page_size = page_size

    def page_count(self):
        return math.ceil(len(self.items) / self.page_size)

    def get_page(self, number):
        start = (number - 1) * self.page_size
        return self.items[start : start + self.page_size]

    def has_next(self, number):
        return number < self.page_count()
