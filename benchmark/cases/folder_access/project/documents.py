"""Documents that people can share by folder."""

from access_rules import BLOCKED, EDIT, AccessRules
from folders import get_folder


class AccessDenied(Exception):
    pass


class Documents:
    def __init__(self):
        self.texts = {}
        self.access = AccessRules()

    def create(self, path, text):
        self.texts[path] = text

    def open(self, person, path):
        if self.access.get_level(person, get_folder(path)) == BLOCKED:
            raise AccessDenied(path)
        return self.texts[path]

    def edit(self, person, path, text):
        if self.access.get_level(person, get_folder(path)) != EDIT:
            raise AccessDenied(path)
        self.texts[path] = text

    def shared_with(self, path):
        """Return the people who can open a document, with their level."""
        return self.access.get_people(get_folder(path))
