import pytest

from checkout import get_total


def test_total_without_coupons():
    assert get_total([1000, 250]) == 1250


@pytest.mark.parametrize(("code", "total"), [("SAVE10", 9000), ("MINUS20", 8000)])
def test_one_coupon(code, total):
    assert get_total([10000], [code]) == total


def test_refuses_an_unknown_coupon():
    with pytest.raises(ValueError):
        get_total([1000], ["FREE"])
