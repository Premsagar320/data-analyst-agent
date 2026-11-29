"""Run logger for the data-analyst agent.

Appends one row to logs/runs.csv after every agent run with:
    timestamp, model, mode, question, retries, seconds, had_error
"""

import csv
import os
import time
from datetime import datetime, timezone

LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
LOG_FILE = os.path.join(LOG_DIR, "runs.csv")
FIELDNAMES = ["timestamp", "model", "mode", "question", "retries", "seconds", "had_error"]
OLD_FIELDNAMES = ["timestamp", "model", "question", "retries", "seconds", "had_error"]


def _ensure_log_file():
    """Create logs/ directory and write CSV header if the file doesn't exist yet.

    If an existing runs.csv lacks the 'mode' column, migrate it in-place without crashing.
    """
    os.makedirs(LOG_DIR, exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as fh:
            csv.DictWriter(fh, fieldnames=FIELDNAMES).writeheader()
        return

    # Check existing header
    try:
        with open(LOG_FILE, "r", newline="", encoding="utf-8") as fh:
            first_line = fh.readline()
        cols = [c.strip() for c in first_line.strip().split(",") if c.strip()]
        if cols and "mode" not in cols:
            # Migrate old runs.csv to include 'mode'
            with open(LOG_FILE, "r", newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                rows = list(reader)
            for r in rows:
                if "mode" not in r or not r["mode"]:
                    r["mode"] = "fixed"
            with open(LOG_FILE, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=FIELDNAMES, extrasaction="ignore")
                writer.writeheader()
                for r in rows:
                    writer.writerow(r)
    except Exception as exc:
        # Fallback: do not crash agent logging if migration fails
        print(f"[logger] warning: migration check failed ({exc})")


def log_run(*, model: str, question: str, retries: int, seconds: float, had_error: bool, mode: str = "tools"):
    """Append one row to logs/runs.csv."""
    _ensure_log_file()
    row = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "model": model,
        "mode": mode,
        "question": question,
        "retries": retries,
        "seconds": round(seconds, 3),
        "had_error": int(had_error),
    }
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as fh:
        csv.DictWriter(fh, fieldnames=FIELDNAMES).writerow(row)
