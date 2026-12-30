from task_order import get_order


def test_a_needed_task_comes_first():
    assert get_order({"test": ["build"], "build": []}) == ["build", "test"]


def test_every_task_is_included_once():
    needs = {"build": [], "test": ["build"], "lint": ["build"]}
    assert sorted(get_order(needs)) == ["build", "lint", "test"]
