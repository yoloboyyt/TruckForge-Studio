from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from assets.providers.common import (
    persist_source, read_package_metadata, safe_extract_zip, sha256_path, source_record,
)
from assets.scanner.models import ImportSource


@dataclass(frozen=True, slots=True)
class PaintJobPackerReport:
    source: dict
    vehicles: int
    paintjobs: int
    materials: int
    from_cache: bool


class PaintJobPackerProvider:
    REPOSITORY_URL = "https://github.com/Carsmaniac/paintjob-packer"
    SOURCE_NAME = "Paint Job Packer"

    def __init__(self, settings, importer, output_root):
        self.settings = settings
        self.importer = importer
        self.output_root = Path(output_root)

    def find_existing(self):
        candidates = [Path(value) for value in self.settings.get("paintjob_packer_paths", [])]
        home = Path.home()
        candidates.extend((home / "paintjob-packer", home / "Downloads/paintjob-packer"))
        if os.name == "nt":
            candidates.extend((Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Paint Job Packer",
                               Path(os.environ.get("LOCALAPPDATA", home)) / "Paint Job Packer"))
        return tuple(dict.fromkeys(path.resolve() for path in candidates if self.is_source(path)))

    @staticmethod
    def is_source(path):
        path = Path(path)
        return path.is_dir() and any(path.rglob("*.pjpproject")) or path.is_dir() and any(path.rglob("*.json"))

    def import_zip(self, archive):
        archive = Path(archive).resolve()
        fingerprint = sha256_path(archive)
        extracted = self.output_root / "sources" / fingerprint
        root = safe_extract_zip(archive, extracted) if not extracted.exists() else self._content_root(extracted)
        return self.connect(root, package_name=archive.name, archive_hash=fingerprint)

    def connect(self, directory, package_name="paintjob-packer", archive_hash=""):
        directory = Path(directory).resolve()
        if not self.is_source(directory):
            raise ValueError("Deze map bevat geen herkenbare Paint Job Packer-databestanden.")
        outcome = self.importer.import_assets(
            directory, ImportSource.PAINT_JOB_PACKER, self.output_root / "database"
        )
        fingerprint = archive_hash or sha256_path(directory)
        license_path = next((path for name in ("LICENSE", "LICENSE.md", "COPYING")
                             if (path := directory / name).is_file()), None)
        license_info = f"Zie {license_path}" if license_path else "Licentie niet lokaal aangetroffen; controleer de officiële bron vóór distributie."
        record = source_record(self.SOURCE_NAME, package_name, directory, fingerprint,
                               license_info, read_package_metadata(directory), self._git_commit(directory))
        result = outcome.result
        record.update({"vehicles_found": len(result.vehicles), "paintjobs_found": len(result.paintjobs),
                       "materials_found": len(result.materials)})
        persist_source(self.settings, "paintjob_packer", record)
        self.settings.set("paintjob_packer_paths", [str(directory)])
        return PaintJobPackerReport(record, len(result.vehicles), len(result.paintjobs),
                                    len(result.materials), result.from_cache)

    def check_for_changes(self):
        found = self.find_existing()
        if not found:
            return None
        return self.connect(found[0])

    @staticmethod
    def _git_commit(root):
        head = root / ".git/HEAD"
        if not head.is_file(): return ""
        value = head.read_text(encoding="ascii", errors="ignore").strip()
        if value.startswith("ref: "):
            ref = root / ".git" / value[5:]
            return ref.read_text(encoding="ascii", errors="ignore").strip() if ref.is_file() else ""
        return value

    @staticmethod
    def _content_root(extracted):
        children = [item for item in extracted.iterdir() if item.is_dir()]
        return children[0] if len(children) == 1 else extracted
