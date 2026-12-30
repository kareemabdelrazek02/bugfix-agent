import pytest

from editor import Editor

EDITS = {
    "write": (lambda editor: editor.write(" new"), "one two new"),
    "delete": (lambda editor: editor.delete_last_word(), "one"),
    "replace": (lambda editor: editor.replace("two", "2"), "one 2"),
}


@pytest.fixture
def editor():
    """An editor with the text "one two" and one change that can be redone."""
    editor = Editor()
    editor.write("one two")
    editor.write(" three")
    editor.undo()
    return editor


@pytest.mark.parametrize("name", EDITS)
def test_redo_does_nothing_after_any_edit(editor, name):
    edit, expected = EDITS[name]
    edit(editor)
    editor.redo()
    assert editor.text == expected


@pytest.mark.parametrize("name", EDITS)
def test_every_edit_can_be_undone_and_redone(editor, name):
    edit, expected = EDITS[name]
    edit(editor)
    editor.undo()
    assert editor.text == "one two"
    editor.redo()
    assert editor.text == expected


def test_several_changes_can_be_redone():
    editor = Editor()
    for text in ("a", "b", "c"):
        editor.write(text)
    editor.undo()
    editor.undo()
    editor.redo()
    editor.redo()
    assert editor.text == "abc"
