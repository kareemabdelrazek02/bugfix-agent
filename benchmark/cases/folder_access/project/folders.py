"""Folder names such as "Team/Salaries"."""


def contains(folder, other):
    """Return whether other is the folder itself or lies somewhere inside it."""
    return other == folder or other.startswith(f"{folder}/")


def get_folder(document):
    return document.rpartition("/")[0]
