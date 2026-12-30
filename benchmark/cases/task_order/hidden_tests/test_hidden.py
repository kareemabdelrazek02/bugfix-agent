import pytest

from task_order import get_order


@pytest.mark.parametrize(
    "needs",
    [
        {"deploy": ["test"], "test": ["build"], "build": []},
        {"e": ["d"], "d": ["c"], "c": ["b"], "b": ["a"], "a": []},
        # Two paths lead to the same task.
        {"top": ["left", "right"], "left": ["base"], "right": ["base"], "base": []},
        {"top": ["base", "left"], "left": ["base"], "base": []},
        {"a": [], "b": [], "c": ["a"]},
        {},
    ],
)
def test_every_task_runs_once_and_after_the_tasks_it_needs(needs):
    order = get_order(needs)
    assert sorted(order) == sorted(needs)
    for task, needed_tasks in needs.items():
        for needed in needed_tasks:
            assert order.index(needed) < order.index(task)


@pytest.mark.parametrize(
    "needs",
    [
        {"a": ["b"], "b": ["a"]},
        {"a": ["a"]},
        {"start": ["a"], "a": ["b"], "b": ["c"], "c": ["a"]},
    ],
)
def test_tasks_that_need_each_other_are_an_error(needs):
    with pytest.raises(ValueError):
        get_order(needs)
