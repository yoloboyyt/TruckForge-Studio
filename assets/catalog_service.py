from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path

from ets2.database.repository import TemplateRepository


@dataclass(frozen=True, slots=True)
class AssetCategoryStatus:
    name: str
    installed: int
    total: int

    @property
    def complete(self) -> bool:
        return self.installed == self.total


class AssetCatalogService:
    """Computes truthful installation status from the live catalog and filesystem."""

    def __init__(self, repository: TemplateRepository, project_root: Path):
        self.repository = repository
        self.project_root = project_root.resolve()

    def statuses(self) -> tuple[AssetCategoryStatus, ...]:
        vehicles = self.repository.templates()
        ets2 = [item for item in vehicles if item.game.upper() == "ETS2"]
        ats = [item for item in vehicles if item.game.upper() == "ATS"]
        template_count = sum(self.template_available(item) for item in vehicles)
        preview_count = sum(self.preview_available(item) for item in vehicles)
        paintjob_total = sum(len(item.paintjobs) for item in vehicles)
        installed_paintjobs = len(self._records("paintjob_database.json"))
        ai_root = self.project_root / "assets" / "ai"
        ai_assets = sum(path.is_file() for path in ai_root.rglob("*")) if ai_root.exists() else 0
        return (
            self._vehicle_status("ETS2", ets2),
            self._vehicle_status("ATS", ats),
            AssetCategoryStatus("Templates", template_count, len(vehicles)),
            AssetCategoryStatus("Previews", preview_count, len(vehicles)),
            AssetCategoryStatus("Paintjobs", min(installed_paintjobs, paintjob_total), paintjob_total),
            AssetCategoryStatus("AI Assets", ai_assets, ai_assets),
        )

    def template_available(self, vehicle) -> bool:
        return self._available(vehicle.uv_template)

    def preview_available(self, vehicle) -> bool:
        return self._available(vehicle.preview)

    def _vehicle_status(self, name, vehicles):
        return AssetCategoryStatus(
            name, sum(self.template_available(item) for item in vehicles), len(vehicles)
        )

    def _available(self, value: str) -> bool:
        if not value:
            return False
        path = Path(value)
        if not path.is_absolute():
            path = self.project_root / path
        return path.is_file()

    def _records(self, filename: str) -> list[dict]:
        records = []
        for directory in self.repository.extension_dirs:
            path = directory / filename
            if not path.is_file():
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                records.extend(data.get("records", []))
            except (OSError, json.JSONDecodeError):
                continue
        return records
