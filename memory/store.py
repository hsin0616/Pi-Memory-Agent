"""持久層：把記憶存成 JSON 檔，重啟後讀得回來，並用 id 去重。
load()/_persist()/add() 要你填。"""
from __future__ import annotations
import json
import os
from pathlib import Path
from memory.privacy import redact_secrets

class JsonStore:
    def __init__(self, path: str):
        self.path = Path(path)
        self.items = []
        self.load()

    def load(self) -> list[dict]:
        """
        Load memory observations from JSON file.
        If file does not exist, invalid JSON, or content is not a list,
        use an empty list.
        """
        if not self.path.exists():
            self.items = []
            return self.items

        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if isinstance(data, list):
                self.items = data
            else:
                self.items = []

        except (json.JSONDecodeError, OSError):
            self.items = []

        return self.items

    def _persist(self) -> None:
        """
        Persist current memory observations to JSON file.
        """
        self.path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.items, f, ensure_ascii=False, indent=2)

    def add(self, obs: dict) -> bool:
        """
        Add one observation.
        If the same id already exists, skip it.
        Return True if added, False if duplicated.

        Task 2 extension:
        Redact common secrets before persisting memory to disk.
        """
        # Make a copy so we do not mutate the original observation object.
        obs = dict(obs)

        # Redact secrets in summary before storing.
        if "summary" in obs and isinstance(obs["summary"], str):
            obs["summary"] = redact_secrets(obs["summary"])

        obs_id = obs.get("id")

        if any(item.get("id") == obs_id for item in self.items):
            return False

        self.items.append(obs)
        self._persist()
        return True

    def all(self) -> list[dict]:
        return list(self.items)

    def clear(self) -> None:
        self.items = []
        self._persist()
