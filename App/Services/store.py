from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import List

from App.Core.Models import Incident

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
INC_FILE = DATA_DIR / "incidents.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)
if not INC_FILE.exists():
    INC_FILE.write_text("[]", encoding="utf-8")


def read_incidents() -> List[Incident]:
    raw = json.loads(INC_FILE.read_text(encoding="utf-8"))
    return [Incident(**item) for item in raw]


def write_incidents(items: List[Incident]) -> None:
    """Atomically replace the JSON store so readers never observe a partial file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = json.dumps([item.model_dump(mode="json") for item in items], indent=2)
    fd, temporary_path = tempfile.mkstemp(prefix="incidents-", suffix=".tmp", dir=DATA_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        Path(temporary_path).replace(INC_FILE)
    except Exception:
        try:
            os.unlink(temporary_path)
        except FileNotFoundError:
            pass
        raise
