from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from editor.engine.project_serializer import ProjectSerializer
from editor.engine.scs_exporter import SCSExporter, SCSExportResult
from editor.project.project import Project
from editor.project.project_manager import ProjectManager


@dataclass(frozen=True, slots=True)
class SaveResult:
    project_file: Path
    export: SCSExportResult
    installed_mod: Path | None = None


class ProjectSaveService:
    def __init__(self, projects: ProjectManager, serializer=None, exporter=None, documents=None):
        self.projects = projects
        self.serializer = serializer or ProjectSerializer()
        self.exporter = exporter or SCSExporter()
        self.documents = Path(documents or Path.home() / "Documents")

    def save(self, project: Project) -> SaveResult:
        slug = SCSExporter._token(project.name)
        project_root = self.documents / "ETS2 AI Skin Studio" / "Projects" / slug
        project_file = self.serializer.save(project, project_root / f"{slug}.ets2skin")
        export = self.exporter.export(project, project_root / "exports" / f"{slug}.scs")
        installed = None
        if project.metadata.get("auto_export", False):
            configured = project.metadata.get("mod_directory")
            game_folder = "American Truck Simulator" if project.game.upper() == "ATS" else "Euro Truck Simulator 2"
            mod_directory = Path(configured) if configured else self.documents / game_folder / "mod"
            mod_directory.mkdir(parents=True, exist_ok=True)
            installed = mod_directory / export.archive.name
            shutil.copy2(export.archive, installed)
        self.projects.saved()
        return SaveResult(project_file, export, installed)
