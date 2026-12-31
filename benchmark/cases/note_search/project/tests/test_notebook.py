import pytest

from notebook import Notebook


@pytest.fixture
def notebook():
    notebook = Notebook()
    notebook.add("Shopping list", "milk and bread")
    notebook.add("Holiday", "Buy a map and milk")
    return notebook


def test_finds_words_in_titles_and_texts(notebook):
    assert notebook.search("shopping") == ["Shopping list"]
    assert notebook.search("Milk") == ["Holiday", "Shopping list"]
    assert notebook.search("cheese") == []


def test_finds_new_words_after_a_change(notebook):
    notebook.rename(1, "Party")
    notebook.rewrite(2, "Book a hotel")
    assert notebook.search("party") == ["Party"]
    assert notebook.search("hotel") == ["Holiday"]


def test_suggests_words(notebook):
    assert notebook.suggest("m") == ["map", "milk"]
