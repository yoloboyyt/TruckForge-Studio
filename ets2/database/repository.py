from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Literal

VehicleKind = Literal["truck", "trailer"]


@dataclass(frozen=True, slots=True)
class VehicleDefinition:
    id: str
    kind: VehicleKind
    manufacturer: str
    model: str
    name: str
    game: str
    game_path: str
    uv_template: str
    preview: str
    chassis: tuple[str, ...] = ()
    cabins: tuple[str, ...] = ()
    variants: tuple[str, ...] = ()
    paintjobs: tuple[str, ...] = ()
    dlc: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, Any], default_kind: VehicleKind) -> "VehicleDefinition":
        required = ("id", "name", "game_path")
        missing = [key for key in required if not raw.get(key)]
        if missing:
            raise ValueError(f"Voertuig mist verplichte velden {missing}: {raw.get('id', '<zonder id>')}")
        kind = raw.get("kind", default_kind)
        if kind not in ("truck", "trailer"):
            raise ValueError(f"Ongeldig voertuigtype: {kind}")
        return cls(
            id=raw["id"], kind=kind, manufacturer=raw.get("manufacturer", "SCS Software"),
            model=raw.get("model", raw["name"]), name=raw["name"], game=raw.get("game", "ETS2"),
            game_path=raw["game_path"], uv_template=raw.get("uv_template", ""), preview=raw.get("preview", ""),
            chassis=tuple(raw.get("chassis", ())), cabins=tuple(raw.get("cabins", ())),
            variants=tuple(raw.get("variants", ())), paintjobs=tuple(raw.get("paintjobs", ())),
            dlc=raw.get("dlc"), metadata=dict(raw.get("metadata", {})),
        )


class TemplateRepository:
    """Merged, data-driven vehicle catalog supporting drop-in DLC/mod asset packs."""

    def __init__(self, database_dir: Path | None = None, extension_dirs: Iterable[Path] = ()):
        self.database_dir = (database_dir or Path(__file__).parent).resolve()
        self.extension_dirs = tuple(Path(path).resolve() for path in extension_dirs)
        self._vehicles: dict[str, VehicleDefinition] = {}
        self.reload()

    def reload(self) -> None:
        vehicles: dict[str, VehicleDefinition] = {}
        sources = (self.database_dir, *self.extension_dirs)
        for directory in sources:
            if not directory.exists():
                continue
            for path in sorted(directory.rglob("*.json")):
                if path.name in (
                    "template_database.json",
                    "paintjob_database.json",
                    "material_database.json",
                ):
                    continue
                default_kind: VehicleKind = "trailer" if "trailer" in path.stem else "truck"
                with path.open("r", encoding="utf-8") as stream:
                    content = json.load(stream)
                records = (content.get("vehicles") or content.get("records") or []) if isinstance(content, dict) else content
                if not isinstance(records, list):
                    raise ValueError(f"Catalogus bevat geen lijst: {path}")
                for raw in records:
                    vehicle = VehicleDefinition.from_dict(raw, default_kind)
                    if vehicle.id in vehicles:
                        if vehicle.metadata.get("source_format"):
                            vehicle = self._merge(vehicles[vehicle.id], vehicle)
                        else:
                            raise ValueError(f"Dubbel voertuig-id '{vehicle.id}' in {path}")
                    vehicles[vehicle.id] = vehicle
        self._vehicles = vehicles

    @property
    def trucks(self) -> list[VehicleDefinition]:
        return self.templates("truck")

    @property
    def trailers(self) -> list[VehicleDefinition]:
        return self.templates("trailer")

    def templates(self, target: str = "both") -> list[VehicleDefinition]:
        result = self._vehicles.values()
        if target in ("truck", "trailer"):
            result = (vehicle for vehicle in result if vehicle.kind == target)
        return sorted(result, key=lambda vehicle: (vehicle.manufacturer.casefold(), vehicle.name.casefold()))

    def get(self, vehicle_id: str) -> VehicleDefinition | None:
        return self._vehicles.get(vehicle_id)

    def require(self, vehicle_id: str) -> VehicleDefinition:
        vehicle = self.get(vehicle_id)
        if vehicle is None:
            raise KeyError(f"Onbekend voertuig: {vehicle_id}")
        return vehicle

    def asset_status(self, vehicle: VehicleDefinition, project_root: Path | None = None) -> dict[str, bool]:
        root = project_root or self.database_dir.parents[1]
        return {
            "uv_template": bool(vehicle.uv_template) and (root / vehicle.uv_template).exists(),
            "preview": bool(vehicle.preview) and (root / vehicle.preview).exists(),
        }

    def add_extension_directory(self, directory: Path) -> None:
        directory = directory.resolve()
        if directory not in self.extension_dirs:
            self.extension_dirs = (*self.extension_dirs, directory)
        self.reload()

    @staticmethod
    def _merge(base: VehicleDefinition, imported: VehicleDefinition) -> VehicleDefinition:
        from dataclasses import replace
        metadata = dict(base.metadata)
        metadata.update(imported.metadata)
        base_priority = int(base.metadata.get("template_priority", 10))
        imported_priority = int(imported.metadata.get("template_priority", 50))
        preferred_template = imported.uv_template if imported.uv_template and imported_priority >= base_priority else base.uv_template
        return replace(
            base,
            kind=imported.kind,
            game=imported.game or base.game,
            game_path=imported.game_path or base.game_path,
            uv_template=preferred_template,
            preview=imported.preview or base.preview,
            chassis=imported.chassis or base.chassis,
            cabins=imported.cabins or base.cabins,
            variants=imported.variants or base.variants,
            paintjobs=imported.paintjobs or base.paintjobs,
            metadata=metadata,
        )
