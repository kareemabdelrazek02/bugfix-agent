"""Finds notes by their words without reading every note."""

from words import get_words


class SearchIndex:
    def __init__(self):
        self.note_ids = {}
        # Remembered because a note may already have changed when it is updated.
        self.words = {}

    def add(self, note):
        self.words[note.id] = get_words(f"{note.title} {note.text}")
        for word in self.words[note.id]:
            self.note_ids.setdefault(word, set()).add(note.id)

    def remove(self, note):
        for word in self.words.pop(note.id, set()):
            self.note_ids[word].discard(note.id)

    def update(self, note):
        self.remove(note)
        self.add(note)

    def find(self, word):
        return self.note_ids.get(word.lower(), set())

    def complete(self, start):
        """Return the words that begin like this and occur in at least one note."""
        start = start.lower()
        return sorted(
            word
            for word, ids in self.note_ids.items()
            if ids and word.startswith(start)
        )
