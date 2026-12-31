import pytest

from group import Group
from overview import format_overview
from settlement import suggest_payments
from shares import split_equally

PEOPLE = ["Anna", "Ben", "Carla", "Dan", "Eva", "Finn", "Gina"]


def settle(group):
    for payment in suggest_payments(group.balances):
        group.add_payment(*payment)
    assert set(group.balances.values()) == {0}
    assert format_overview(group) == ["Everything is settled."]


@pytest.mark.parametrize("amount", [10000, 1, 5, 99, 20000, 12345])
@pytest.mark.parametrize("count", [2, 3, 6, 7])
def test_equal_expenses_can_be_settled(amount, count):
    group = Group(PEOPLE)
    group.add_expense("Anna", amount, PEOPLE[:count])
    assert sum(group.balances.values()) == 0
    settle(group)


@pytest.mark.parametrize("amount", [10000, 1, 100, 12345])
@pytest.mark.parametrize("weights", [(1, 2, 3), (1, 1, 1), (2, 2, 3)])
def test_weighted_expenses_can_be_settled(amount, weights):
    group = Group(PEOPLE)
    group.add_weighted_expense("Ben", amount, dict(zip(PEOPLE, weights, strict=False)))
    assert sum(group.balances.values()) == 0
    settle(group)


@pytest.mark.parametrize("amount", [10000, 20000, 12345, 5])
def test_equal_shares_differ_by_one_cent_at_most(amount):
    shares = split_equally(amount, PEOPLE).values()
    assert sum(shares) == amount
    assert max(shares) - min(shares) <= 1


def test_a_real_debt_of_one_cent_is_still_shown():
    group = Group(["Anna", "Ben"])
    group.add_expense("Anna", 2, ["Anna", "Ben"])
    assert format_overview(group) == [
        "Anna gets back 0.01 euros",
        "Ben owes 0.01 euros",
    ]
