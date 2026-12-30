from itertools import permutations

import pytest

import coupons
from checkout import get_total


@pytest.mark.parametrize(
    ("codes", "total"),
    [
        (("SAVE10", "MINUS20"), 7000),
        (("HALF", "MINUS5"), 4500),
        (("SAVE10", "HALF", "MINUS5"), 4000),
        (("SAVE10", "MINUS20", "MINUS5"), 6500),
    ],
)
def test_percentages_come_first_in_any_order_of_the_codes(codes, total):
    for order in permutations(codes):
        assert get_total([10000], order) == total


def test_the_total_is_never_negative():
    assert get_total([3000], ["MINUS20", "HALF"]) == 0


def test_the_rule_also_holds_for_coupons_added_later(monkeypatch):
    added = coupons.Coupon("SAVE20", "percent", 20)
    monkeypatch.setattr(coupons, "COUPONS", [*coupons.COUPONS, added])
    assert get_total([10000], ["MINUS20", "SAVE20"]) == 6000
