"""A notebook with a search."""

from dataclasses import dataclass

from search_index import SearchIndex


@dataclass
class Note:
    id: int
    title: str
    text: str


class Notebook:
    def __init__(self):
        self.notes = {}
        self.index = SearchIndex()

    def add(self, title, text=""):
        note = Note(len(self.notes) + 1, title, text)
        self.notes[note.id] = note
        self.index.add(note)
        return note.id

    def rename(self, note_id, title):
        note = self.notes[note_id]
        note.title = title
        self.index.update(note)

    def rewrite(self, note_id, text):
        note = self.notes[note_id]
        note.text = text
        self.index.update(note)

    def replace_everywhere(self, old, new):
        for note in self.notes.values():
            note.title = note.title.replace(old, new)
            note.text = note.text.replace(old, new)
            self.index.update(note)

    def search(self, word):
        """Return the titles of all notes that contain the word."""
        return sorted(self.notes[note_id].title for note_id in self.index.find(word))

    def suggest(self, start):
        """Return words to choose from while someone is typing a search."""
        return self.index.complete(start)
