from itertools import permutations

import pytest

from documents import AccessDenied, Documents

LEVELS = {
    "Team": "edit",
    "Team/Salaries": "blocked",
    "Team/Salaries/Public": "view",
    "Team/Salaries/Public/Drafts": "edit",
}


def create_documents(folders):
    documents = Documents()
    for folder in LEVELS:
        documents.create(f"{folder}/a.txt", folder)
        documents.create(f"{folder}/Other/a.txt", folder)
    for folder in folders:
        documents.access.set("ben", folder, LEVELS[folder])
    return documents


def test_a_changed_folder_does_not_open_a_blocked_subfolder():
    documents = create_documents(["Team", "Team/Salaries"])
    documents.access.set("ben", "Team", "view")
    with pytest.raises(AccessDenied):
        documents.open("ben", "Team/Salaries/a.txt")
    assert documents.open("ben", "Team/a.txt") == "Team"
    assert documents.shared_with("Team/Salaries/a.txt") == {}


@pytest.mark.parametrize("order", list(permutations(LEVELS)))
def test_the_order_of_the_rules_does_not_matter(order):
    documents = create_documents(order)
    for folder, level in LEVELS.items():
        for path in (f"{folder}/a.txt", f"{folder}/Other/a.txt"):
            expected = {} if level == "blocked" else {"ben": level}
            assert documents.shared_with(path) == expected
            if level == "blocked":
                with pytest.raises(AccessDenied):
                    documents.open("ben", path)
            else:
                assert documents.open("ben", path) == folder
            if level == "edit":
                documents.edit("ben", path, folder)
            else:
                with pytest.raises(AccessDenied):
                    documents.edit("ben", path, "changed")


def test_a_rule_can_still_be_changed_later():
    documents = create_documents(["Team", "Team/Salaries"])
    documents.access.set("ben", "Team/Salaries", "view")
    assert documents.open("ben", "Team/Salaries/a.txt") == "Team/Salaries"


def test_rules_of_other_people_have_no_effect():
    documents = create_documents(["Team"])
    documents.access.set("anna", "Team/Salaries", "blocked")
    assert documents.shared_with("Team/Salaries/a.txt") == {"ben": "edit"}
