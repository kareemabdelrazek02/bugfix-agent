"""Combines nested dictionaries."""


def merge(base, changes):
    """Return base with the changes applied. Nested dictionaries are combined."""
    result = base.copy()
    for key, value in changes.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = value
    return result
