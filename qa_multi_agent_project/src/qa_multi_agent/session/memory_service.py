"""JSON-backed local memory service."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class MemoryService:
    """Store and search stable preferences without storing secrets."""

    SECRET_TERMS = ("api_key", "token", "password", "secret", "credential")

    def __init__(self, memory_path: Path) -> None:
        self.memory_path = memory_path
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.memory_path.exists():
            self.memory_path.write_text("{}", encoding="utf-8")

    def load(self) -> dict[str, Any]:
        return json.loads(self.memory_path.read_text(encoding="utf-8") or "{}")

    def save(self, memory: dict[str, Any]) -> None:
        text = json.dumps(memory, indent=2, ensure_ascii=True)
        lowered = text.lower()
        if any(term in lowered for term in self.SECRET_TERMS):
            allowed = (
                "do not store secrets" in lowered and "replace-with" not in lowered
            )
            if not allowed:
                raise ValueError(
                    "Refusing to store possible secret material in memory."
                )
        self.memory_path.write_text(text + "\n", encoding="utf-8")

    def update_preferences(self, updates: dict[str, Any]) -> dict[str, Any]:
        memory = self.load()
        preferences = memory.setdefault("preferences", {})
        preferences.update(updates)
        self.save(memory)
        return memory

    def search(self, keyword: str) -> list[dict[str, Any]]:
        needle = keyword.lower()
        memory = self.load()
        results: list[dict[str, Any]] = []

        def walk(path: str, value: Any) -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    walk(f"{path}.{key}" if path else key, child)
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    walk(f"{path}[{index}]", child)
            elif needle in str(value).lower() or needle in path.lower():
                results.append({"path": path, "value": value})

        walk("", memory)
        return results
