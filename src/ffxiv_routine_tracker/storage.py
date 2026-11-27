"""Local JSON storage for routine tracker data."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from typing import Any


@dataclass
class RoutineEntry:
    name: str
    kind: str  # "daily", "weekly", "cooldown"
    last_done: str | None = None
    cooldown_hours: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "RoutineEntry":
        return RoutineEntry(
            name=data["name"],
            kind=data["kind"],
            last_done=data.get("last_done"),
            cooldown_hours=data.get("cooldown_hours"),
        )


@dataclass
class CharacterData:
    name: str
    routines: dict[str, RoutineEntry] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "routines": {name: entry.to_dict() for name, entry in self.routines.items()},
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "CharacterData":
        char = CharacterData(name=data["name"])
        for name, entry_data in data.get("routines", {}).items():
            char.routines[name] = RoutineEntry.from_dict(entry_data)
        return char


@dataclass
class StoreData:
    characters: dict[str, CharacterData] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "characters": {
                name: char.to_dict() for name, char in self.characters.items()
            }
        }

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "StoreData":
        store = StoreData()
        for name, char_data in data.get("characters", {}).items():
            store.characters[name] = CharacterData.from_dict(char_data)
        return store


class Storage:
    """Reads/writes tracker data to a local JSON file."""

    def __init__(self, path: str) -> None:
        self.path = path

    def load(self) -> StoreData:
        if not os.path.exists(self.path):
            return StoreData()
        with open(self.path, "r", encoding="utf-8") as handle:
            raw = handle.read().strip()
        if not raw:
            return StoreData()
        data = json.loads(raw)
        return StoreData.from_dict(data)

    def save(self, store: StoreData) -> None:
        directory = os.path.dirname(os.path.abspath(self.path))
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as handle:
            json.dump(store.to_dict(), handle, indent=2)

    @staticmethod
    def default_path() -> str:
        home = os.path.expanduser("~")
        return os.path.join(home, ".ffxiv_routines.json")
