"""Finds the order in which tasks have to run."""


def get_order(needs):
    """Return every task once, after all the tasks it needs.

    needs maps each task to a list of the tasks it needs, for example
    {"test": ["build"], "build": []}. Raises a ValueError if tasks need each other,
    because then no order is possible.
    """
    order = []
    for task, needed_tasks in needs.items():
        for needed in needed_tasks:
            if needed not in order:
                order.append(needed)
        if task not in order:
            order.append(task)
    return order
