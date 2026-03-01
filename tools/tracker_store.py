"""
TrackerStore — persists all applications to a JSON file
So your data survives server restarts.
"""

import json
import threading
import uuid
from datetime import datetime
from pathlib import Path


DATA_FILE = Path("outputs/applications.json")


class TrackerStore:
    def __init__(self):
        self._lock = threading.Lock()
        self._data: list[dict] = []
        self._load()

    def _load(self):
        DATA_FILE.parent.mkdir(exist_ok=True)
        if DATA_FILE.exists():
            try:
                self._data = json.loads(DATA_FILE.read_text())
            except Exception:
                self._data = []

    def _save(self):
        DATA_FILE.write_text(json.dumps(self._data, indent=2))

    def add(self, entry: dict) -> dict:
        with self._lock:
            entry["id"]         = str(uuid.uuid4())[:8]
            entry["applied_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            entry["status"]     = entry.get("status", "applied")
            entry["updated_at"] = entry["applied_at"]
            self._data.append(entry)
            self._save()
            return entry

    def get_all(self) -> list[dict]:
        with self._lock:
            return list(self._data)

    def get(self, app_id: str) -> dict | None:
        with self._lock:
            return next((a for a in self._data if a["id"] == app_id), None)

    def update_status(self, app_id: str, status: str) -> dict | None:
        with self._lock:
            for entry in self._data:
                if entry["id"] == app_id:
                    entry["status"]     = status
                    entry["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                    self._save()
                    return entry
            return None
