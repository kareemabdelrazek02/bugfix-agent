from pagination import Paginator


def test_get_page_returns_the_items_of_that_page():
    paginator = Paginator(list(range(25)), page_size=10)
    assert paginator.get_page(1) == list(range(10))
    assert paginator.get_page(2) == list(range(10, 20))


def test_first_page_has_a_next_page():
    paginator = Paginator(list(range(25)), page_size=10)
    assert paginator.has_next(1)
