from __future__ import annotations

import json
from pathlib import Path


class TemplateRepository:
    """Loads truck and trailer metadata from editable JSON databases."""

    def __init__(self, database_dir: Path | None = None):
        self.database_dir = database_dir or Path(__file__).parent
        self.trucks = self._load("truck_database.json")
        self.trailers = self._load("trailer_database.json")

    def _load(self, filename: str) -> list[dict]:
        path = self.database_dir / filename
        with path.open("r", encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data, list):
            raise ValueError(f"Database moet een lijst bevatten: {path}")
        return data

    def templates(self, target: str) -> list[dict]:
        if target == "truck":
            return list(self.trucks)
        if target == "trailer":
            return list(self.trailers)
        return list(self.trucks) + list(self.trailers)
