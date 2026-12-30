"""Exports contacts as CSV for spreadsheet programs."""

COLUMNS = ("name", "company", "note")


def format_value(value):
    if "," in value:
        return f'"{value}"'
    return value


def export_contacts(contacts):
    rows = [COLUMNS]
    for contact in contacts:
        rows.append([contact[column] for column in COLUMNS])
    return "".join(",".join(map(format_value, row)) + "\n" for row in rows)
