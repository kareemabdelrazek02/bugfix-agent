"""A text editor with undo and redo."""


class Editor:
    def __init__(self):
        self.text = ""
        self.undo_states = []
        self.redo_states = []

    def write(self, text):
        self.undo_states.append(self.text)
        self.redo_states.clear()
        self.text += text

    def delete_last_word(self):
        self.undo_states.append(self.text)
        self.text = " ".join(self.text.split(" ")[:-1])

    def replace(self, old, new):
        self.undo_states.append(self.text)
        self.text = self.text.replace(old, new)

    def undo(self):
        if self.undo_states:
            self.redo_states.append(self.text)
            self.text = self.undo_states.pop()

    def redo(self):
        if self.redo_states:
            self.undo_states.append(self.text)
            self.text = self.redo_states.pop()
