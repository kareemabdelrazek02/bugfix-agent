from shop import Shop


def test_shows_a_price_in_another_currency():
    shop = Shop()
    shop.set_rate("USD", 1.5)
    shop.set_price("lamp", 40)
    assert shop.get_price("lamp") == 40
    assert shop.get_price("lamp", "USD") == 60


def test_shows_the_new_price_after_a_change():
    shop = Shop()
    shop.set_price("lamp", 40)
    assert shop.get_price("lamp") == 40
    shop.set_price("lamp", 30)
    assert shop.get_price("lamp") == 30
