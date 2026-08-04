from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import shutil
import subprocess
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from app.version import VERSION_INFO
from editor.engine.save_service import ProjectSaveService
from editor.project.project import Project


MANUAL_CHECKS = (
    "paintjob_visible", "uv_alignment", "cabin_variant", "chassis_variant",
    "colors", "transparency", "thumbnail", "crash_free",
)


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
    status: str = "Test vereist"


class GameValidationService:
    ERROR_PATTERN = re.compile(
        r"(?:<ERROR>|error|failed|unable to find|not found|duplicate unit)", re.IGNORECASE
    )

    def __init__(self, save_service: ProjectSaveService, settings, documents=None):
        self.save_service = save_service
        self.settings = settings
        self.documents = Path(documents or getattr(settings, "documents", None) or Path.home() / "Documents")
        self.record_directory = self.documents / "TruckForge Studio" / "Validation"

    def test_mod(self, project: Project, launch: bool = False) -> ValidationReport:
        save_result = self.save_service.save(project)
        game_folder = self._game_folder(project.game)
        configured = self.settings.get(f"{project.game.lower()}_mod_directory")
        mod_directory = Path(configured) if configured else self.documents / game_folder / "mod"
        mod_directory.mkdir(parents=True, exist_ok=True)
        installed = mod_directory / save_result.export.archive.name
        shutil.copy2(save_result.export.archive, installed)
        executable = self.settings.get(f"{project.game.lower()}_executable")
        if launch and executable and Path(executable).is_file():
            subprocess.Popen([str(executable)])
        log_file = self.documents / game_folder / "game.log.txt"
        game_tested = log_file.is_file() and log_file.stat().st_mtime >= installed.stat().st_mtime
        errors = self._log_errors(log_file, project) if game_tested else ()
        status = "Mislukt" if errors else "Test vereist" if not game_tested else "Structureel geldig"
        return ValidationReport(
            structural_valid=True, game_tested=game_tested, game_ready=False,
            installed_mod=installed, log_file=log_file if log_file.is_file() else None,
            errors=errors, variants=self._variants(project, not errors), status=status,
        )

    def certify(
        self, project: Project, report: ValidationReport, confirmations: dict[str, bool],
        game_version: str, cabin: str, chassis: str, asset_version: str,
        template_path: str, asset_source: str,
    ) -> dict:
        missing = [name for name in MANUAL_CHECKS if not confirmations.get(name, False)]
        required = {
            "game_version": game_version, "cabin": cabin, "chassis": chassis,
            "asset_version": asset_version, "template_path": template_path,
            "asset_source": asset_source,
        }
        empty = [name for name, value in required.items() if not str(value).strip()]
        ready = report.structural_valid and report.game_tested and not report.errors and not missing and not empty
        hashes = self._artifact_hashes(report.installed_mod, Path(template_path))
        record = {
            "schema_version": 1,
            "product": VERSION_INFO.product_name,
            "version": VERSION_INFO.version,
            "release_channel": VERSION_INFO.release_channel,
            "build": VERSION_INFO.build,
            "tested_at": datetime.now(timezone.utc).isoformat(),
            "game": project.game, "game_version": game_version,
            "vehicle_id": project.vehicle_id, "vehicle_kind": project.vehicle_kind,
            "cabin": cabin, "chassis": chassis,
            "paintjob": project.name, "asset_version": asset_version,
            "template_path": str(Path(template_path).resolve()), "asset_source": asset_source,
            "confirmations": {name: bool(confirmations.get(name)) for name in MANUAL_CHECKS},
            "structural_valid": report.structural_valid,
            "game_log_valid": report.game_tested and not report.errors,
            "errors": list(report.errors), "hashes": hashes,
            "status": "Game-ready" if ready else "Mislukt",
        }
        signature = hmac.new(self._signing_key(), self._canonical(record), hashlib.sha256).hexdigest()
        record["signature"] = signature
        self.record_directory.mkdir(parents=True, exist_ok=True)
        path = self.record_directory / f"{project.game.lower()}_{self._token(project.vehicle_id)}_{self._token(cabin)}_{self._token(chassis)}.json"
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(path)
        project.metadata["validation_record"] = str(path)
        project.metadata["validation"] = {"game_ready": ready, "status": record["status"]}
        return record

    def matrix(self) -> tuple[dict, ...]:
        if not self.record_directory.is_dir():
            return ()
        rows = []
        for path in sorted(self.record_directory.glob("*.json")):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
                signature = record.pop("signature", "")
                valid_signature = hmac.compare_digest(
                    signature, hmac.new(self._signing_key(), self._canonical(record), hashlib.sha256).hexdigest()
                )
                record["signature"] = signature
                if not valid_signature:
                    record["status"] = "Mislukt"
                elif not self._hashes_current(record):
                    record["status"] = "Verouderd na wijziging"
                rows.append(record)
            except (OSError, json.JSONDecodeError, KeyError):
                continue
        return tuple(rows)

    def _hashes_current(self, record):
        template = Path(record["template_path"])
        expected = record.get("hashes", {}).get("template")
        return bool(expected and template.is_file() and self._sha256(template) == expected)

    def _artifact_hashes(self, archive: Path | None, template: Path):
        if archive is None or not archive.is_file() or not template.is_file():
            raise ValueError("Export of template ontbreekt; validatierecord kan niet worden ondertekend.")
        return {"scs": self._sha256(archive), "template": self._sha256(template)}

    def _signing_key(self):
        value = self.settings.get("validation_signing_key")
        if not value:
            value = secrets.token_hex(32)
            self.settings.set("validation_signing_key", value)
        return bytes.fromhex(value)

    def _log_errors(self, path: Path, project: Project) -> tuple[str, ...]:
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as error:
            return (str(error),)
        identifiers = (project.vehicle_id.lower(), self._token(project.name))
        return tuple(line.strip() for line in lines[-5000:]
                     if self.ERROR_PATTERN.search(line) and any(token in line.lower() for token in identifiers))[-100:]

    @staticmethod
    def _variants(project, valid):
        rows = []
        for category, key in (("cabine", "cabins"), ("chassis", "chassis"), ("variant", "variants"), ("paintjob", "paintjobs")):
            for name in project.metadata.get("vehicle", {}).get(key, []):
                rows.append(VariantValidation(category, str(name), valid, "Geldig" if valid else "Validatiefout"))
        return tuple(rows)

    @staticmethod
    def _sha256(path):
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()

    @staticmethod
    def _canonical(record):
        return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

    @staticmethod
    def _game_folder(game):
        return "American Truck Simulator" if str(game).upper() == "ATS" else "Euro Truck Simulator 2"

    @staticmethod
    def _token(value):
        return re.sub(r"[^a-z0-9_]+", "_", str(value).lower()).strip("_")
