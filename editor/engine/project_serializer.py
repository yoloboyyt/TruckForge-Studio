from __future__ import annotations

import json
from pathlib import Path

from editor.layers.types import LayerType
from editor.project.project import Project


class ProjectSerializer:
    """Persists project metadata plus self-contained raster layer assets."""

    def save(self, project: Project, destination: Path) -> Path:
        destination.parent.mkdir(parents=True, exist_ok=True)
        layer_directory = destination.parent / f"{destination.stem}_assets"
        layer_directory.mkdir(exist_ok=True)
        layers = []
        for index, layer in enumerate(project.layers.all()):
            record = {
                "id": layer.id, "name": layer.name,
                "type": layer.type.name if layer.type else None,
                "visible": layer.visible, "locked": layer.locked,
                "opacity": layer.opacity,
                "blend_mode": getattr(layer, "blend_mode", "normal"),
                "parent_group_id": getattr(layer, "parent_group_id", None),
                "position": [layer.position.x(), layer.position.y()],
                "rotation": layer.rotation,
                "scale": [layer.scale_x, layer.scale_y],
                "metadata": layer.metadata,
            }
            pixmap = getattr(layer, "pixmap", None)
            if pixmap is not None and not pixmap.isNull():
                asset = layer_directory / f"{index:03d}_{layer.id}.png"
                if not pixmap.save(str(asset), "PNG"):
                    raise OSError(f"Laag kon niet worden opgeslagen: {layer.name}")
                record["asset"] = asset.name
            layers.append(record)
        payload = {
            "schema_version": 1,
            "project": {
                "uuid": project.uuid, "name": project.name, "version": project.version,
                "author": project.author, "company": project.company,
                "vehicle_id": project.vehicle_id, "vehicle_kind": project.vehicle_kind,
                "game": project.game, "template": project.template,
                "metadata": project.metadata,
            },
            "layers": layers,
        }
        temporary = destination.with_suffix(destination.suffix + ".tmp")
        temporary.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(destination)
        return destination
