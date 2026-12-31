import pytest

from documents import AccessDenied, Documents


@pytest.fixture
def documents():
    documents = Documents()
    documents.create("Team/plan.txt", "Plan")
    documents.create("Team/Salaries/2026.txt", "Secret")
    documents.access.set("ben", "Team", "edit")
    documents.access.set("ben", "Team/Salaries", "blocked")
    return documents


def test_a_rule_also_applies_to_subfolders(documents):
    documents.access.set("anna", "Team", "view")
    assert documents.open("anna", "Team/Salaries/2026.txt") == "Secret"
    assert documents.shared_with("Team/Salaries/2026.txt") == {"anna": "view"}


def test_a_subfolder_can_be_blocked(documents):
    documents.edit("ben", "Team/plan.txt", "New plan")
    assert documents.open("ben", "Team/plan.txt") == "New plan"
    with pytest.raises(AccessDenied):
        documents.open("ben", "Team/Salaries/2026.txt")


def test_people_without_a_rule_have_no_access(documents):
    with pytest.raises(AccessDenied):
        documents.open("carla", "Team/plan.txt")


def test_view_does_not_allow_editing(documents):
    documents.access.set("ben", "Team", "view")
    with pytest.raises(AccessDenied):
        documents.edit("ben", "Team/plan.txt", "New plan")
