import pytest

from notebook import Notebook


@pytest.fixture
def notebook():
    notebook = Notebook()
    notebook.add("Shopping list", "milk and bread")
    notebook.add("Holiday", "Buy a map and milk")
    return notebook


def test_old_words_are_not_found_after_renaming(notebook):
    notebook.rename(1, "Party")
    assert notebook.search("shopping") == []
    assert notebook.search("milk") == ["Holiday", "Party"]


def test_old_words_are_not_found_after_rewriting(notebook):
    notebook.rewrite(1, "cheese")
    assert notebook.search("bread") == []
    assert notebook.search("milk") == ["Holiday"]
    assert notebook.search("shopping") == ["Shopping list"]


def test_old_words_are_not_found_after_replacing_them_everywhere(notebook):
    notebook.replace_everywhere("milk", "juice")
    assert notebook.search("milk") == []
    assert notebook.search("juice") == ["Holiday", "Shopping list"]


def test_old_words_are_not_suggested(notebook):
    notebook.rename(1, "Party")
    notebook.rewrite(2, "Book a hotel")
    assert notebook.suggest("sh") == []
    assert notebook.suggest("m") == ["milk"]


def test_a_word_that_moves_between_title_and_text_is_still_found(notebook):
    notebook.rewrite(1, "shopping for the party")
    notebook.rename(1, "Friday")
    assert notebook.search("shopping") == ["Friday"]
    notebook.rewrite(1, "")
    assert notebook.search("shopping") == []


def test_several_changes_in_a_row(notebook):
    for title in ("One", "Two", "Three"):
        notebook.rename(1, title)
    assert notebook.search("one") == notebook.search("two") == []
    assert notebook.search("three") == ["Three"]
