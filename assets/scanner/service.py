from __future__ import annotations

from pathlib import Path
from dataclasses import dataclass

from assets.scanner.cache import ScanCache
from assets.scanner.database_writer import DatabaseWriter
from assets.scanner.models import ImportSource, ScanResult
from assets.scanner.scanner import AssetScanner


class AssetImportService:
    """Application service coordinating fingerprinting, cache, scan and database output."""

    def __init__(self, scanner: AssetScanner, cache: ScanCache, writer: DatabaseWriter, packer=None):
        self.scanner = scanner
        self.cache = cache
        self.writer = writer
        self.packer = packer

    def scan(self, source_path: Path, source: ImportSource, use_cache=True, progress=None, cancelled=None) -> ScanResult:
        source_path = source_path.resolve()
        if not source_path.exists(): raise FileNotFoundError(source_path)
        original_source = source_path
        source_path = self._prepare_packed_installation(source_path, source)
        fingerprint_root = original_source if original_source.is_dir() else original_source.parent
        extensions = self.scanner.EXTENSIONS | ({".scs"} if source_path != original_source else set())
        fingerprint = self.cache.fingerprint(fingerprint_root, extensions)
        if use_cache:
            cached = self.cache.load(original_source, source.value, fingerprint)
            if cached is not None: return cached
        if source_path.is_dir():
            signatures = self.cache.signatures(source_path, self.scanner.EXTENSIONS)
            entry_cache = self.cache.load_entries(original_source, source.value) if use_cache else {}
            result, entries = self.scanner.scan_incremental(
                source_path, source, fingerprint, signatures, entry_cache, progress, cancelled
            )
            self.cache.save_entries(original_source, source.value, signatures, entries)
        else:
            result = self.scanner.scan(source_path, source, fingerprint, progress, cancelled)
        self.cache.save(result, original_source)
        return result

    def _prepare_packed_installation(self, source_path, source):
        if source not in (ImportSource.ETS2, ImportSource.ATS) or not source_path.is_dir():
            return source_path
        if (source_path / "def").is_dir():
            return source_path
        archives = sorted(source_path.glob("*.scs"))
        if not archives:
            return source_path
        if self.packer is None or not self.packer.available:
            from integrations.scs.packer import SCSPackerError
            raise SCSPackerError(
                "Gepakte HashFS-assets gevonden, maar de officiële SCS Game Archive Packer "
                "is niet ingesteld. Uitgepakte assets blijven ondersteund."
            )
        fingerprint = self.cache.fingerprint(source_path, {".scs"})
        extracted = self.cache.directory.parent / "extracted" / fingerprint
        marker = extracted / ".complete"
        if not marker.is_file():
            extracted.mkdir(parents=True, exist_ok=True)
            for archive in archives:
                self.packer.extract(archive, extracted)
            marker.write_text("ok", encoding="ascii")
        return extracted

    def generate_databases(self, result: ScanResult, output_directory: Path):
        return self.writer.write(result, output_directory)

    def import_assets(self, source_path: Path, source: ImportSource, output_directory: Path, use_cache=True, progress=None, cancelled=None):
        result = self.scan(source_path, source, use_cache, progress, cancelled)
        databases = self.generate_databases(result, output_directory)
        return ImportOutcome(result, databases)


@dataclass(frozen=True, slots=True)
class ImportOutcome:
    result: ScanResult
    databases: dict[str, Path]
