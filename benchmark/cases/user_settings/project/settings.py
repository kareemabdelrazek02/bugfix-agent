"""Settings of each user, based on the defaults."""

from merge import merge

DEFAULTS = {
    "language": "en",
    "editor": {"font_size": 12, "theme": "light"},
}


class SettingsStore:
    def __init__(self):
        self.changes = {}

    def save(self, user, changes):
        self.changes[user] = merge(self.changes.get(user, {}), changes)

    def load(self, user):
        return merge(DEFAULTS, self.changes.get(user, {}))
