"""A text editor with undo and redo."""


class Editor:
    def __init__(self):
        self.text = ""
        self.undo_states = []
        self.redo_states = []

    def change_text(self, text):
        self.undo_states.append(self.text)
        self.redo_states.clear()
        self.text = text

    def write(self, text):
        self.change_text(self.text + text)

    def delete_last_word(self):
        self.change_text(" ".join(self.text.split(" ")[:-1]))

    def replace(self, old, new):
        self.change_text(self.text.replace(old, new))

    def undo(self):
        if self.undo_states:
            self.redo_states.append(self.text)
            self.text = self.undo_states.pop()

    def redo(self):
        if self.redo_states:
            self.undo_states.append(self.text)
            self.text = self.redo_states.pop()
