from __future__ import annotations

import shutil
import json
import zipfile
from datetime import datetime, timezone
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
    def __init__(self, projects: ProjectManager, serializer=None, exporter=None, documents=None, settings=None):
        self.projects = projects
        self.serializer = serializer or ProjectSerializer()
        self.exporter = exporter or SCSExporter()
        self.documents = Path(documents or Path.home() / "Documents")
        self.settings = settings

    def save(self, project: Project) -> SaveResult:
        slug = SCSExporter._token(project.name)
        configured_root = project.metadata.get("project_directory") or (self.settings.get("project_directory") if self.settings else None)
        projects = Path(configured_root) if configured_root else self.documents / "TruckForge Studio" / "Projects"
        project_root = projects / slug
        backups_enabled = project.metadata.get("automatic_backups", self.settings.get("automatic_backups", True) if self.settings else True)
        if backups_enabled:
            self._backup(project, project_root, slug)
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

    def _backup(self, project, project_root, slug):
        existing = [
            project_root / f"{slug}.ets2skin",
            project_root / "exports" / f"{slug}.scs",
        ]
        existing = [path for path in existing if path.is_file()]
        if not existing:
            return None
        backup_root = self.documents / "TruckForge Studio" / "Backups" / slug
        backup_root.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        destination = backup_root / f"{slug}_{stamp}.backup.zip"
        with zipfile.ZipFile(destination.with_suffix(".tmp"), "w", zipfile.ZIP_DEFLATED) as archive:
            for path in existing:
                archive.write(path, path.name)
            archive.writestr("project-metadata.json", json.dumps(project.metadata, indent=2, default=str))
        destination.with_suffix(".tmp").replace(destination)
        return destination
