"""Finds the order in which tasks have to run."""

from graphlib import CycleError, TopologicalSorter


def get_order(needs):
    """Return every task once, after all the tasks it needs.

    needs maps each task to a list of the tasks it needs, for example
    {"test": ["build"], "build": []}. Raises a ValueError if tasks need each other,
    because then no order is possible.
    """
    try:
        return list(TopologicalSorter(needs).static_order())
    except CycleError as error:
        raise ValueError("Some tasks need each other") from error
