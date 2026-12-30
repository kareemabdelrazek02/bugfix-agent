from contacts_export import export_contacts


def test_exports_one_line_per_contact():
    contacts = [
        {"name": "Anna", "company": "Acme", "note": "Friend"},
        {"name": "Ben", "company": "Bolt", "note": ""},
    ]
    assert export_contacts(contacts) == (
        "name,company,note\nAnna,Acme,Friend\nBen,Bolt,\n"
    )


def test_quotes_values_with_a_comma():
    contact = {"name": "Anna", "company": "Smith, Jones & Co", "note": "Friend"}
    assert export_contacts([contact]).endswith('Anna,"Smith, Jones & Co",Friend\n')
