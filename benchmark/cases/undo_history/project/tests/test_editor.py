from editor import Editor


def test_undo_and_redo():
    editor = Editor()
    editor.write("one")
    editor.write(" two")
    editor.undo()
    assert editor.text == "one"
    editor.redo()
    assert editor.text == "one two"


def test_delete_last_word_can_be_undone():
    editor = Editor()
    editor.write("one two")
    editor.delete_last_word()
    assert editor.text == "one"
    editor.undo()
    assert editor.text == "one two"


def test_redo_does_nothing_after_writing():
    editor = Editor()
    editor.write("one")
    editor.undo()
    editor.write("two")
    editor.redo()
    assert editor.text == "two"
