from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QPointF

from app.services.vehicle_selection import VehicleSelection, VehicleSelectionService
from editor.layers.background_layer import BackgroundLayer
from editor.layers.layer import Layer
from editor.layers.layer_factory import LayerFactory
from editor.layers.types import LayerType
from editor.project.project import Project
from editor.project.project_manager import ProjectManager


@dataclass(frozen=True, slots=True)
class VehicleWorkflowResult:
    project: Project
    selection: VehicleSelection
    background: Layer
    template: Layer


class EditorWorkflowService:
    """Coordinates the editor's click-to-design use cases outside the UI."""

    def __init__(self, projects: ProjectManager, vehicles: VehicleSelectionService):
        self.projects = projects
        self.vehicles = vehicles

    def select_vehicle(self, vehicle_id: str) -> VehicleWorkflowResult:
        vehicle = self.vehicles.catalog.require(vehicle_id)
        template_path = self.vehicles.resolve_asset_path(vehicle.uv_template)
        template = LayerFactory.template(str(template_path))
        if not template.is_valid:
            raise FileNotFoundError(f"UV-template niet gevonden: {template_path}")

        current = self.projects.current
        if current is not None and current.vehicle_id == vehicle_id:
            background = next(
                (layer for layer in current.layers.all()
                 if layer.metadata.get("role") == "background"), None
            )
            current_template = next(
                (layer for layer in current.layers.all()
                 if layer.type == LayerType.TEMPLATE), None
            )
            if background is not None and current_template is not None:
                selection = self.vehicles.select(vehicle_id)
                return VehicleWorkflowResult(
                    current, selection, background, current_template
                )
        if current is None or current.vehicle_id != vehicle_id:
            self.projects.create()

        selection = self.vehicles.select(vehicle_id)
        project = self.projects.current
        project.layers.clear()
        width, height = template.width, template.height
        background = BackgroundLayer(width, height)
        self._center(background, width, height)
        self._center(template, width, height)
        project.layers.add(background)
        project.layers.add(template)
        project.metadata["canvas_size"] = [width, height]
        self.projects.modified()
        return VehicleWorkflowResult(project, selection, background, template)

    def import_image(self, filename: str | Path) -> tuple[Project, Layer]:
        project = self.projects.current or self.projects.create()
        layer = LayerFactory.image(str(filename))
        if not layer.is_valid:
            raise ValueError(f"Afbeelding kan niet worden geladen: {filename}")
        canvas_width, canvas_height = project.metadata.get(
            "canvas_size", [layer.width, layer.height]
        )
        self._center(layer, canvas_width, canvas_height)
        project.layers.add(layer)
        self.projects.modified()
        return project, layer

    @staticmethod
    def center_layer(layer: Layer, project: Project) -> None:
        width, height = project.metadata.get(
            "canvas_size", [getattr(layer, "width", 1), getattr(layer, "height", 1)]
        )
        EditorWorkflowService._center(layer, width, height)

    @staticmethod
    def _center(layer: Layer, canvas_width: int, canvas_height: int) -> None:
        width = getattr(layer, "width", 0) * getattr(layer, "scale_x", 1.0)
        height = getattr(layer, "height", 0) * getattr(layer, "scale_y", 1.0)
        layer.position = QPointF((canvas_width - width) / 2, (canvas_height - height) / 2)
