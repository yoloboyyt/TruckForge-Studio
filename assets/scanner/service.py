from __future__ import annotations

from pathlib import Path

from assets.scanner.cache import ScanCache
from assets.scanner.database_writer import DatabaseWriter
from assets.scanner.models import ImportSource, ScanResult
from assets.scanner.scanner import AssetScanner


class AssetImportService:
    """Application service coordinating fingerprinting, cache, scan and database output."""

    def __init__(self, scanner: AssetScanner, cache: ScanCache, writer: DatabaseWriter):
        self.scanner = scanner
        self.cache = cache
        self.writer = writer

    def scan(self, source_path: Path, source: ImportSource, use_cache=True) -> ScanResult:
        source_path = source_path.resolve()
        if not source_path.exists(): raise FileNotFoundError(source_path)
        fingerprint_root = source_path if source_path.is_dir() else source_path.parent
        fingerprint = self.cache.fingerprint(fingerprint_root, self.scanner.EXTENSIONS)
        if use_cache:
            cached = self.cache.load(source_path, source.value, fingerprint)
            if cached is not None: return cached
        result = self.scanner.scan(source_path, source, fingerprint)
        self.cache.save(result)
        return result

    def generate_databases(self, result: ScanResult, output_directory: Path):
        return self.writer.write(result, output_directory)
