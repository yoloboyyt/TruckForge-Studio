from __future__ import annotations

import json
import os
import sys
from pathlib import Path


class BuiltinTemplateResources:
    """Read-only discovery for development, portable and installed distributions."""

    def __init__(self, root=None, edition=None):
        self.root = Path(root).resolve() if root else self.discover_root()
        detected = "full" if (self.root / "templates/manifest.json").is_file() else "standard"
        self.edition = (edition or os.environ.get("TRUCKFORGE_EDITION") or detected).casefold()

    @staticmethod
    def discover_root():
        candidates = []
        if getattr(sys, "_MEIPASS", None): candidates.append(Path(sys._MEIPASS) / "resources")
        executable = Path(sys.executable).resolve().parent
        candidates.extend((executable / "resources", executable / "_internal/resources",
                           Path(__file__).resolve().parents[2] / "resources"))
        return next((path for path in candidates if path.is_dir()), candidates[-1])

    @property
    def available(self): return self.edition == "full" and all(self.index_path(game).is_file() for game in ("ETS2", "ATS"))

    def index_path(self, game): return self.root / "templates" / game.lower() / "index.json"

    def load_index(self, game):
        if self.edition != "full": return {"index_version": 1, "game": game.upper(), "records": []}
        path = self.index_path(game)
        if not path.is_file(): return {"index_version": 1, "game": game.upper(), "records": []}
        return json.loads(path.read_text(encoding="utf-8"))

    def resolve(self, resource_path):
        target = (self.root / resource_path).resolve()
        if self.root != target and self.root not in target.parents: raise ValueError("Ongeldig resourcepad")
        return target

    def open_template(self, record):
        path = self.resolve(record["resource_path"])
        if path.suffix.lower() != ".png" or not path.is_file():
            raise ValueError("Voor directe editorweergave is een ingebouwde PNG-template vereist.")
        return path

    def assert_read_only_target(self, path):
        target = Path(path).resolve()
        if target == self.root or self.root in target.parents:
            raise PermissionError("Ingebouwde templates zijn read-only applicatie-assets.")
