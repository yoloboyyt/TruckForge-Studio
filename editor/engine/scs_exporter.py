from __future__ import annotations

import re
import json
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path

from PIL import Image
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter, QTransform

from editor.layers.types import LayerType
from editor.project.project import Project
from app.version import VERSION_INFO


@dataclass(frozen=True, slots=True)
class SCSExportResult:
    archive: Path
    texture: str
    files: tuple[str, ...]


class SCSExporter:
    """Renders, validates and packages a conventional ETS2/ATS paintjob mod."""

    def __init__(self, packer=None):
        self.packer = packer

    def export(self, project: Project, destination: Path) -> SCSExportResult:
        self._validate_project(project)
        slug = self._token(project.name or "ets2_ai_skin")
        vehicle = self._token(project.vehicle_id)
        kind = "trailer_owned" if project.vehicle_kind == "trailer" else "truck"
        texture_root = f"vehicle/{kind}/upgrade/paintjob"
        texture = f"{texture_root}/{slug}"
        definition = f"def/vehicle/{kind}/{project.vehicle_id}/paint_job/{slug}.sii"
        destination.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.TemporaryDirectory(prefix="ets2_skin_export_") as temporary:
            root = Path(temporary)
            composite = self.render(project)
            png = root / "source.png"
            composite.save(str(png), "PNG")
            dds = root / f"{slug}.dds"
            with Image.open(png) as image:
                image.convert("RGBA").save(dds, pixel_format="DXT5")
            thumbnail = composite.scaled(
                276, 162, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            icon = root / "mod_icon.jpg"
            thumbnail.save(str(icon), "JPG", 90)

            files = {
                "manifest.sii": self._manifest(project, slug).encode(),
                "description.txt": f"Paintjob voor {project.vehicle_id}, gemaakt met TruckForge Studio.\n".encode(),
                "mod_icon.jpg": icon.read_bytes(),
                "truckforge-build.json": json.dumps({
                    "product": VERSION_INFO.product_name,
                    "version": VERSION_INFO.version,
                    "release_channel": VERSION_INFO.release_channel,
                    "build": VERSION_INFO.build,
                    "vehicle_id": project.vehicle_id,
                    "vehicle_kind": project.vehicle_kind,
                    "game": project.game,
                }, indent=2).encode(),
                f"{texture}.dds": dds.read_bytes(),
                f"{texture}.tobj": f"map 2d\n/{texture}.dds\n".encode(),
                f"{texture}.mat": (
                    'material : "eut2.dif.spec.add.env" {\n'
                    f' texture[0] : "/{texture}.tobj"\n}}\n'
                ).encode(),
                definition: self._definition(project, slug, vehicle).encode(),
            }
            self._validate_files(files, texture, definition)
            temporary_archive = destination.with_suffix(destination.suffix + ".tmp")
            if self.packer is not None and self.packer.available:
                package_root = root / "package"
                for name, content in files.items():
                    path = package_root / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(content)
                self.packer.create(package_root, temporary_archive)
            else:
                with zipfile.ZipFile(temporary_archive, "w", zipfile.ZIP_DEFLATED) as archive:
                    for name, content in files.items():
                        archive.writestr(name, content)
            temporary_archive.replace(destination)
        return SCSExportResult(destination, texture, tuple(sorted(files)))

    def render(self, project: Project) -> QImage:
        width, height = project.metadata.get("canvas_size", (0, 0))
        if not width or not height:
            raise ValueError("Project heeft geen geldige canvasafmetingen.")
        image = QImage(width, height, QImage.Format.Format_ARGB32)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        for layer in project.layers.all():
            if not layer.visible or layer.type == LayerType.TEMPLATE:
                continue
            pixmap = getattr(layer, "pixmap", None)
            if pixmap is None or pixmap.isNull():
                continue
            painter.save()
            painter.setOpacity(layer.opacity)
            painter.setCompositionMode({
                "normal": QPainter.CompositionMode.CompositionMode_SourceOver,
                "multiply": QPainter.CompositionMode.CompositionMode_Multiply,
                "screen": QPainter.CompositionMode.CompositionMode_Screen,
                "overlay": QPainter.CompositionMode.CompositionMode_Overlay,
            }.get(
                getattr(layer, "blend_mode", "normal"),
                QPainter.CompositionMode.CompositionMode_SourceOver,
            ))
            painter.translate(layer.position)
            painter.rotate(layer.rotation)
            painter.setTransform(
                QTransform.fromScale(layer.scale_x, layer.scale_y), True
            )
            painter.drawPixmap(QPointF(0, 0), pixmap)
            painter.restore()
        painter.end()
        return image

    @staticmethod
    def _validate_project(project):
        if not project.vehicle_id or project.vehicle_kind not in ("truck", "trailer"):
            raise ValueError("Selecteer eerst een truck of trailer.")
        if not project.metadata.get("export_profile"):
            raise ValueError("Exportinstellingen ontbreken voor dit voertuig.")
        if project.layers.count() == 0:
            raise ValueError("Het project bevat geen exporteerbare lagen.")

    @staticmethod
    def _validate_files(files, texture, definition):
        required = {
            "manifest.sii", "description.txt", "mod_icon.jpg", "truckforge-build.json",
            f"{texture}.dds", f"{texture}.tobj", f"{texture}.mat", definition,
        }
        missing = required.difference(files)
        if missing:
            raise ValueError(f"Onvolledige modstructuur: {sorted(missing)}")
        if not files[f"{texture}.dds"].startswith(b"DDS "):
            raise ValueError("Ongeldige DDS-uitvoer.")
        if f"/{texture}.dds".encode() not in files[f"{texture}.tobj"]:
            raise ValueError("TOBJ verwijst niet naar de gegenereerde DDS.")
        if f"/{texture}.tobj".encode() not in files[f"{texture}.mat"]:
            raise ValueError("MAT verwijst niet naar de gegenereerde TOBJ.")

    @staticmethod
    def _token(value):
        token = re.sub(r"[^a-z0-9_]+", "_", str(value).lower()).strip("_")
        return token[:32] or "paintjob"

    @staticmethod
    def _manifest(project, slug):
        return (
            "SiiNunit\n{\nmod_package : .package_name {\n"
            f' package_version: "1.0"\n display_name: "{project.name}"\n'
            f' author: "{project.author or "TruckForge Studio"}"\n'
            ' category[]: "paint_job"\n icon: "mod_icon.jpg"\n'
            ' description_file: "description.txt"\n}\n}\n'
        )

    @staticmethod
    def _definition(project, slug, vehicle):
        return (
            "SiiNunit\n{\n"
            f"accessory_paint_job_data : {slug}.{vehicle}.paint_job {{\n"
            f' name: "{project.name}"\n price: 1\n unlock: 0\n'
            f' icon: "{slug}"\n stock: true\n base_color: (1, 1, 1)\n'
            "base_color_locked: true\n}\n}\n"
        )
