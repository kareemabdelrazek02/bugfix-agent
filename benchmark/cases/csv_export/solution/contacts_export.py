"""Exports contacts as CSV for spreadsheet programs."""

import csv
import io

COLUMNS = ("name", "company", "note")


def export_contacts(contacts):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(COLUMNS)
    for contact in contacts:
        writer.writerow([contact[column] for column in COLUMNS])
    return output.getvalue()
