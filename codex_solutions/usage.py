"""Save actual input/output/reasoning token counts for this task."""

import json
import os
import sqlite3
import sys
import time
import tempfile
from pathlib import Path


def export():
    base = Path(__file__).resolve().parent
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    connection = sqlite3.connect((home / "state_5.sqlite").as_uri()+"?mode=ro", uri=True)
    row = connection.execute("SELECT rollout_path FROM threads WHERE id=?", (os.environ["CODEX_THREAD_ID"],)).fetchone()
    connection.close()
    rows = []
    for line in Path(row[0]).read_text(encoding="utf8").splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    usage = [{"timestamp": r["timestamp"], **r["payload"]} for r in rows if r["type"] == "token_usage_record"]
    if not usage:
        raise RuntimeError("Actual token usage unavailable")
    complete = any(r.get("payload", {}).get("type") in {"task_complete", "task_completed"}
                   and r["timestamp"] >= usage[-1]["timestamp"] for r in rows if r["type"] == "event_msg")
    counts = usage[-1]["thread_token_usage"]
    result = {"source": "Actual Codex token_usage_record", "scope": "Entire classification task conversation",
              "usage": counts, "responses": usage, "complete": complete,
              "notes": ["Reasoning tokens are included in output_tokens.", "Cached tokens are included in input_tokens.",
                        "Repeated input context is counted on each request.", "RMB cost unknown because Codex token pricing was not provided."]}
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=base, suffix=".tmp", delete=False) as stream:
        json.dump(result, stream, indent=2)
        temporary = Path(stream.name)
    try:
        for attempt in range(20):
            try:
                os.replace(temporary, base / "token_usage.json")
                break
            except PermissionError:
                if attempt == 19:
                    raise
                time.sleep(0.2)
    finally:
        temporary.unlink(missing_ok=True)
    return complete


if __name__ == "__main__":
    while True:
        complete = export()
        if complete or "--watch" not in sys.argv:
            break
        time.sleep(3)
