from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any


class ImportSource(StrEnum):
    ETS2 = "ets2"
    ATS = "ats"
    PAINT_JOB_PACKER = "paint_job_packer"
    UNPACKED_ASSETS = "unpacked_assets"
    ASSET_FOLDER = "asset_folder"


@dataclass(slots=True)
class VehicleAsset:
    id: str
    kind: str
    game: str
    manufacturer: str = ""
    model: str = ""
    variant: str = ""
    chassis: list[str] = field(default_factory=list)
    cabins: list[str] = field(default_factory=list)
    game_path: str = ""
    uv_template: str = ""
    preview: str = ""
    paintjobs: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class TemplateAsset:
    id: str
    vehicle_id: str
    path: str
    format: str
    role: str = "uv_template"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class PaintjobAsset:
    id: str
    vehicle_id: str
    definition: str
    masks: list[str] = field(default_factory=list)
    suitable_for: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class MaterialAsset:
    id: str
    path: str
    format: str
    textures: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ScanResult:
    root: str
    source: str
    fingerprint: str
    files_scanned: int = 0
    vehicles: list[VehicleAsset] = field(default_factory=list)
    templates: list[TemplateAsset] = field(default_factory=list)
    paintjobs: list[PaintjobAsset] = field(default_factory=list)
    materials: list[MaterialAsset] = field(default_factory=list)
    previews: list[str] = field(default_factory=list)
    manifests: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    from_cache: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ScanResult":
        payload = dict(data)
        payload["vehicles"] = [VehicleAsset(**item) for item in payload.get("vehicles", [])]
        payload["templates"] = [TemplateAsset(**item) for item in payload.get("templates", [])]
        payload["paintjobs"] = [PaintjobAsset(**item) for item in payload.get("paintjobs", [])]
        payload["materials"] = [MaterialAsset(**item) for item in payload.get("materials", [])]
        return cls(**payload)

    @property
    def truck_count(self):
        return sum(vehicle.kind == "truck" for vehicle in self.vehicles)

    @property
    def trailer_count(self):
        return sum(vehicle.kind == "trailer" for vehicle in self.vehicles)


def relative_posix(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()
