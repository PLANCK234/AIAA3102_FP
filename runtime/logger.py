"""Append-only JSON Lines audit log (one event per line)."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from runtime.schemas import to_jsonable


class ExperimentLogger:
    def __init__(self, path: Path, echo: bool = False):
        self.path = path
        self.echo = echo
        path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, event: str, **fields: Any) -> None:
        row = {"time_utc": datetime.now(timezone.utc).isoformat(), "event": event}
        row.update(to_jsonable(fields))
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
        if self.echo:  # console echo is a convenience; it must never stop a run
            line = f"[{event}] " + _short(fields)
            try:
                print(line, flush=True)
            except UnicodeEncodeError:  # e.g. a Windows console code page without "→"
                print(line.encode("ascii", "backslashreplace").decode("ascii"), flush=True)

    def read(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line]


def _short(fields: dict) -> str:
    text = json.dumps(to_jsonable(fields), ensure_ascii=False)
    return text if len(text) <= 300 else text[:297] + "..."
