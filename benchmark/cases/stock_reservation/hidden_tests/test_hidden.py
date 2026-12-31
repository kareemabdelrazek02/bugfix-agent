import pytest

from storefront import Storefront

THANKS = "Thank you for your order!"


@pytest.fixture
def shop():
    return Storefront(
        stock={"mug": 5, "lamp": 3},
        prices={"mug": 800, "lamp": 1000},
        credit={"anna": 100000, "ben": 100000, "poor": 0},
    )


def test_a_refused_payment_does_not_keep_the_items(shop):
    assert "refused" in shop.buy("poor", {"mug": 5, "lamp": 3})
    assert shop.status("mug") == "in stock"
    assert shop.status("lamp") == "in stock"
    assert shop.buy("anna", {"mug": 5, "lamp": 3}) == THANKS


def test_an_order_with_one_missing_product_does_not_keep_the_others(shop):
    assert "not enough" in shop.buy("anna", {"mug": 5, "lamp": 4})
    assert shop.status("mug") == "in stock"
    assert shop.buy("ben", {"mug": 5, "lamp": 3}) == THANKS


def test_a_failed_order_does_not_free_the_items_of_other_customers(shop):
    assert shop.buy("ben", {"lamp": 2}) == THANKS
    assert "not enough" in shop.buy("anna", {"mug": 1, "lamp": 2})
    assert "refused" in shop.buy("poor", {"mug": 1, "lamp": 1})
    assert "not enough" in shop.buy("anna", {"lamp": 2})
    assert shop.buy("anna", {"lamp": 1}) == THANKS
    assert shop.status("lamp") == "sold out"


def test_a_failed_order_costs_nothing_and_is_not_saved(shop):
    shop.buy("anna", {"mug": 5, "lamp": 4})
    assert shop.orders.payments.credit["anna"] == 100000
    assert shop.orders.open_orders == []
