import csv
import io

import pytest

from contacts_export import export_contacts


@pytest.mark.parametrize(
    "text",
    [
        'Said "call me", then left',
        '"VIP" customer',
        "First line\nSecond line",
        'Line 1, "quoted"\nLine 2',
        '"',
        "Smith, Jones & Co",
        "plain",
    ],
)
@pytest.mark.parametrize("column", ["name", "company", "note"])
def test_a_spreadsheet_reads_back_the_same_text(text, column):
    contact = {"name": "Anna", "company": "Acme", "note": "Friend", column: text}
    exported = export_contacts([contact, contact])

    rows = list(csv.reader(io.StringIO(exported, newline="")))

    expected = [contact["name"], contact["company"], contact["note"]]
    assert rows == [["name", "company", "note"], expected, expected]
