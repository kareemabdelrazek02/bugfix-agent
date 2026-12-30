import pytest

from pagination import Paginator


@pytest.mark.parametrize(
    ("items", "pages"),
    [(25, 3), (21, 3), (5, 1), (10, 1), (20, 2), (0, 0)],
)
def test_page_count(items, pages):
    assert Paginator(list(range(items)), page_size=10).page_count() == pages


def test_the_last_page_can_be_reached():
    paginator = Paginator(list(range(25)), page_size=10)
    assert paginator.has_next(2)
    assert not paginator.has_next(3)
    assert paginator.get_page(3) == [20, 21, 22, 23, 24]


def test_a_full_last_page_has_no_next_page():
    assert not Paginator(list(range(20)), page_size=10).has_next(2)
