"""Records what happens during a run, one JSON object per line."""

import json
from datetime import datetime
from pathlib import Path


class Trace:
    """Keeps all records in memory and, if a path is given, also saves them."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path
        self.records: list[dict] = []
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, type: str, **data: object) -> None:
        now = datetime.now().isoformat(timespec="milliseconds")
        record = {"type": type, "time": now, **data}
        self.records.append(record)
        if self.path is not None:
            # Saved immediately, so that a crash does not lose earlier records.
            with self.path.open("a", encoding="utf-8") as file:
                file.write(json.dumps(record, ensure_ascii=False) + "\n")

    def total(self, type: str, field: str) -> float:
        """Add up one field over all records of a type, for example ("llm", "seconds").

        Values that are missing, such as unreported token counts, count as 0.
        """
        return sum(
            record.get(field) or 0 for record in self.records if record["type"] == type
        )
