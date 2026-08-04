from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from editor.engine.save_service import ProjectSaveService
from editor.project.project import Project


@dataclass(frozen=True, slots=True)
class VariantValidation:
    category: str
    name: str
    valid: bool
    message: str


@dataclass(frozen=True, slots=True)
class ValidationReport:
    structural_valid: bool
    game_tested: bool
    game_ready: bool
    installed_mod: Path | None
    log_file: Path | None
    errors: tuple[str, ...]
    variants: tuple[VariantValidation, ...]


class GameValidationService:
    ERROR_PATTERN = re.compile(
        r"(?:<ERROR>|error|failed|unable to find|not found|duplicate unit)", re.IGNORECASE
    )

    def __init__(self, save_service: ProjectSaveService, settings, documents=None):
        self.save_service = save_service
        self.settings = settings
        self.documents = Path(documents or Path.home() / "Documents")

    def test_mod(self, project: Project, launch: bool = False) -> ValidationReport:
        save_result = self.save_service.save(project)
        game_folder = self._game_folder(project.game)
        mod_directory = self.documents / game_folder / "mod"
        mod_directory.mkdir(parents=True, exist_ok=True)
        installed = mod_directory / save_result.export.archive.name
        shutil.copy2(save_result.export.archive, installed)

        executable = self.settings.get(f"{project.game.lower()}_executable")
        if launch and executable and Path(executable).is_file():
            subprocess.Popen([str(executable)])

        log_file = self.documents / game_folder / "game.log.txt"
        game_tested = log_file.is_file() and log_file.stat().st_mtime >= installed.stat().st_mtime
        errors = self._log_errors(log_file, project) if game_tested else ()
        variants = self._variants(project, not errors)
        report = ValidationReport(
            structural_valid=True,
            game_tested=game_tested,
            game_ready=game_tested and not errors,
            installed_mod=installed,
            log_file=log_file if log_file.is_file() else None,
            errors=errors,
            variants=variants,
        )
        project.metadata["validation"] = {
            "structural_valid": report.structural_valid,
            "game_tested": report.game_tested,
            "game_ready": report.game_ready,
            "errors": list(report.errors),
        }
        return report

    def _log_errors(self, path: Path, project: Project) -> tuple[str, ...]:
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as error:
            return (str(error),)
        identifiers = (project.vehicle_id.lower(), self._token(project.name))
        relevant = []
        for line in lines:
            lowered = line.lower()
            if self.ERROR_PATTERN.search(line) and any(token in lowered for token in identifiers):
                relevant.append(line.strip())
        return tuple(relevant[-100:])

    @staticmethod
    def _variants(project, valid):
        vehicle = project.metadata.get("vehicle", {})
        rows = []
        for category, key in (
            ("cabine", "cabins"), ("chassis", "chassis"),
            ("variant", "variants"), ("paintjob", "paintjobs"),
        ):
            for name in vehicle.get(key, []):
                rows.append(VariantValidation(
                    category, str(name), valid,
                    "Geen relevante game.log-fouten" if valid else "Validatiefout gedetecteerd",
                ))
        return tuple(rows)

    @staticmethod
    def _game_folder(game):
        return "American Truck Simulator" if str(game).upper() == "ATS" else "Euro Truck Simulator 2"

    @staticmethod
    def _token(value):
        return re.sub(r"[^a-z0-9_]+", "_", str(value).lower()).strip("_")
