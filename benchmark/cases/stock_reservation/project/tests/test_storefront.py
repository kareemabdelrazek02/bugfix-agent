import pytest

from storefront import Storefront


@pytest.fixture
def shop():
    return Storefront(
        stock={"mug": 5, "lamp": 1},
        prices={"mug": 800, "lamp": 4000},
        credit={"anna": 10000, "ben": 100},
    )


def test_a_product_is_sold_out_when_all_items_are_ordered(shop):
    assert shop.status("lamp") == "in stock"
    assert shop.buy("anna", {"lamp": 1}) == "Thank you for your order!"
    assert shop.status("lamp") == "sold out"


def test_a_cancelled_order_can_be_bought_again(shop):
    shop.buy("anna", {"lamp": 1})
    shop.orders.cancel(shop.orders.open_orders[0])
    assert shop.status("lamp") == "in stock"
    assert shop.buy("anna", {"lamp": 1}) == "Thank you for your order!"


def test_a_shipped_product_leaves_the_shelf(shop):
    shop.buy("anna", {"mug": 2})
    shop.orders.ship(shop.orders.open_orders[0])
    assert shop.inventory.on_shelf["mug"] == 3
    assert shop.status("mug") == "in stock"


def test_explains_why_an_order_failed(shop):
    assert "not enough" in shop.buy("anna", {"lamp": 2})
    assert "refused" in shop.buy("ben", {"mug": 1})
