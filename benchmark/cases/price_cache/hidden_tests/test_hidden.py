import pytest

from shop import Shop


@pytest.fixture
def shop():
    """A shop in which every price has already been looked at."""
    shop = Shop()
    shop.set_rate("USD", 1.5)
    shop.set_rate("GBP", 0.5)
    shop.set_price("lamp", 40)
    shop.set_price("chair", 100)
    for product in ("lamp", "chair"):
        for currency in ("EUR", "USD", "GBP"):
            shop.get_price(product, currency)
    return shop


@pytest.mark.parametrize(
    ("currency", "price"), [("EUR", 30), ("USD", 45), ("GBP", 15)]
)
def test_a_new_price_is_shown_in_every_currency(shop, currency, price):
    shop.set_price("lamp", 30)
    assert shop.get_price("lamp", currency) == price


def test_a_new_rate_changes_the_price_of_every_product(shop):
    shop.set_rate("USD", 2)
    assert shop.get_price("lamp", "USD") == 80
    assert shop.get_price("chair", "USD") == 200


def test_other_prices_stay_the_same(shop):
    shop.set_price("lamp", 30)
    shop.set_rate("USD", 2)
    assert shop.get_price("chair") == 100
    assert shop.get_price("chair", "GBP") == 50
