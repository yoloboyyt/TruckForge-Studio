from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from editor.project.project import Project
from editor.project.project_manager import ProjectManager
from ets2.database.repository import TemplateRepository, VehicleDefinition


@dataclass(frozen=True, slots=True)
class ExportProfile:
    game: str
    vehicle_id: str
    vehicle_kind: str
    game_path: str
    paintjob_root: str
    texture_format: str = "DDS"
    compression: str = "DXT5"
    mipmaps: bool = True


@dataclass(frozen=True, slots=True)
class VehicleSelection:
    vehicle: VehicleDefinition
    template_path: Path
    preview_path: Path
    export_profile: ExportProfile

    @property
    def template_available(self) -> bool:
        return self.template_path.is_file()

    @property
    def preview_available(self) -> bool:
        return self.preview_path.is_file()


class VehicleSelectionService:
    """Single source of truth for applying catalog vehicles to a project."""

    def __init__(self, catalog: TemplateRepository, projects: ProjectManager, project_root: Path):
        self.catalog = catalog
        self.projects = projects
        self.project_root = project_root.resolve()

    def select(self, vehicle_id: str) -> VehicleSelection:
        vehicle = self.catalog.require(vehicle_id)
        project = self.projects.current or self.projects.create()
        export_profile = self._export_profile(vehicle)
        self._apply(project, vehicle, export_profile)
        return VehicleSelection(
            vehicle=vehicle,
            template_path=self.resolve_asset_path(vehicle.uv_template),
            preview_path=self.resolve_asset_path(vehicle.preview),
            export_profile=export_profile,
        )

    def resolve_asset_path(self, value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else self.project_root / path

    @staticmethod
    def _apply(project: Project, vehicle: VehicleDefinition, profile: ExportProfile) -> None:
        project.vehicle_id = vehicle.id
        project.vehicle_kind = vehicle.kind
        project.truck = vehicle.id if vehicle.kind == "truck" else None
        project.template = vehicle.uv_template
        project.game = vehicle.game
        project.metadata["vehicle"] = {
            "manufacturer": vehicle.manufacturer, "model": vehicle.model,
            "chassis": list(vehicle.chassis), "cabins": list(vehicle.cabins),
            "variants": list(vehicle.variants), "paintjobs": list(vehicle.paintjobs),
            **vehicle.metadata,
        }
        project.metadata["export_profile"] = {
            "game_path": profile.game_path, "paintjob_root": profile.paintjob_root,
            "texture_format": profile.texture_format, "compression": profile.compression,
            "mipmaps": profile.mipmaps,
        }
        project.modified = True

    @staticmethod
    def _export_profile(vehicle: VehicleDefinition) -> ExportProfile:
        paintjob_root = f"{vehicle.game_path}/paint_job/ets2_ai_skin_studio"
        return ExportProfile(vehicle.game, vehicle.id, vehicle.kind, vehicle.game_path, paintjob_root)
