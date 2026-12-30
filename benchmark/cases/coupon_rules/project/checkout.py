"""Calculates what a customer has to pay. All prices are in cents."""

from coupons import find_coupons


def get_total(prices, codes=()):
    total = sum(prices)
    for coupon in find_coupons(codes):
        total = coupon.apply(total)
    return total
