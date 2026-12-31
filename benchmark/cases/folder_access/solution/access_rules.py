"""Decides who may do what in which folder."""

from dataclasses import dataclass

from folders import contains

BLOCKED, VIEW, EDIT = "blocked", "view", "edit"


@dataclass(frozen=True)
class Rule:
    person: str
    folder: str
    level: str


class AccessRules:
    def __init__(self):
        self.rules = []

    def set(self, person, folder, level):
        """Set the level for a folder and for all its subfolders without own rule."""
        self.rules = [
            rule
            for rule in self.rules
            if (rule.person, rule.folder) != (person, folder)
        ]
        self.rules.append(Rule(person, folder, level))

    def get_level(self, person, folder):
        """Return the person's level. Without any rule, a folder is blocked."""
        rules = [
            rule
            for rule in self.rules
            if rule.person == person and contains(rule.folder, folder)
        ]
        if not rules:
            return BLOCKED
        # All these folders contain each other, so the longest name is the closest.
        return max(rules, key=lambda rule: len(rule.folder)).level

    def get_people(self, folder):
        """Return everyone who is not blocked, with their level."""
        people = {rule.person for rule in self.rules}
        levels = {person: self.get_level(person, folder) for person in people}
        return {person: level for person, level in levels.items() if level != BLOCKED}
