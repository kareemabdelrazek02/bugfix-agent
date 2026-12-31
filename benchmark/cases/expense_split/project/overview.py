"""The text that the app shows about a group."""


def format_overview(group):
    lines = []
    for person, cents in group.balances.items():
        if cents > 0:
            lines.append(f"{person} gets back {cents / 100:.2f} euros")
        elif cents < 0:
            lines.append(f"{person} owes {-cents / 100:.2f} euros")
    return lines or ["Everything is settled."]
