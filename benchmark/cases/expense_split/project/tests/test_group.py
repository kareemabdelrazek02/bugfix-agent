from group import Group
from overview import format_overview
from settlement import suggest_payments


def test_an_expense_is_shared():
    group = Group(["Anna", "Ben", "Carla"])
    group.add_expense("Anna", 9000, ["Anna", "Ben", "Carla"])
    assert format_overview(group) == [
        "Anna gets back 60.00 euros",
        "Ben owes 30.00 euros",
        "Carla owes 30.00 euros",
    ]


def test_a_weighted_expense_is_shared():
    group = Group(["Anna", "Ben"])
    group.add_weighted_expense("Anna", 9000, {"Anna": 1, "Ben": 2})
    assert group.balances == {"Anna": 6000, "Ben": -6000}


def test_the_suggested_payments_settle_everything():
    group = Group(["Anna", "Ben", "Carla"])
    group.add_expense("Anna", 9000, ["Anna", "Ben", "Carla"])
    for payment in suggest_payments(group.balances):
        group.add_payment(*payment)
    assert format_overview(group) == ["Everything is settled."]
