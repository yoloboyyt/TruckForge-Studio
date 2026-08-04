from __future__ import annotations

import json
from pathlib import Path


class ApplicationSettings:
    """Small injected settings store with read-only legacy discovery."""

    def __init__(self, documents: Path | None = None):
        self.documents = Path(documents or Path.home() / "Documents")
        self.directory = self.documents / "TruckForge Studio"
        self.path = self.directory / "settings.json"
        self.legacy_directory = self.documents / "ETS2 AI Skin Studio"
        self.data = self._load()
        self._migrate()

    def _load(self):
        if not self.path.is_file():
            return {}
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value
        self.directory.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        temporary.replace(self.path)

    def set_many(self, values):
        self.data.update(values)
        self.directory.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        temporary.replace(self.path)

    def _migrate(self):
        if not self.data or self.data.get("settings_schema", 1) >= 2:
            return
        mapping = {"ets2_path":"ets2_installation", "ats_path":"ats_installation", "template_paths":"template_libraries"}
        changed = {new:self.data[old] for old,new in mapping.items() if old in self.data and new not in self.data}
        if changed:
            backup=self.path.with_suffix(".schema1.backup.json")
            if self.path.is_file() and not backup.exists(): backup.write_bytes(self.path.read_bytes())
            self.data.update(changed)
        self.data["settings_schema"]=2
        self.set_many({})

    def legacy_projects(self) -> tuple[Path, ...]:
        root = self.legacy_directory / "Projects"
        return tuple(sorted(root.rglob("*.ets2skin"))) if root.is_dir() else ()
