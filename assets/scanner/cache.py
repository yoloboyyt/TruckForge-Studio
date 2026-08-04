from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

from assets.scanner.models import ScanResult


class ScanCache:
    """Filesystem cache keyed by source path and a lightweight file fingerprint."""

    def __init__(self, directory: Path):
        self.directory = directory
        self.directory.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def fingerprint(root: Path, extensions: set[str]) -> str:
        digest = hashlib.sha256()
        for directory, names, files in os.walk(root):
            names[:] = sorted(name for name in names if not name.startswith("."))
            for name in sorted(files):
                path = Path(directory) / name
                if path.suffix.lower() not in extensions and name.lower() != "manifest.sii":
                    continue
                stat = path.stat()
                digest.update(str(path.relative_to(root)).encode("utf-8", "replace"))
                digest.update(f"{stat.st_size}:{stat.st_mtime_ns}".encode())
        return digest.hexdigest()

    @staticmethod
    def signatures(root: Path, extensions: set[str]) -> dict[str, str]:
        signatures = {}
        for directory, names, files in os.walk(root):
            names[:] = sorted(name for name in names if not name.startswith("."))
            for name in sorted(files):
                path = Path(directory) / name
                if path.suffix.lower() not in extensions and name.lower() != "manifest.sii":
                    continue
                stat = path.stat()
                signatures[path.relative_to(root).as_posix()] = f"{stat.st_size}:{stat.st_mtime_ns}"
        return signatures

    def _path(self, root: Path, source: str) -> Path:
        key = hashlib.sha256(f"{root.resolve()}|{source}".encode()).hexdigest()
        return self.directory / f"{key}.json"

    def load(self, root: Path, source: str, fingerprint: str) -> ScanResult | None:
        path = self._path(root, source)
        if not path.exists():
            return None
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("fingerprint") != fingerprint:
                return None
            result = ScanResult.from_dict(data)
            result.from_cache = True
            return result
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return None

    def save(self, result: ScanResult, source_root: Path | None = None) -> None:
        path = self._path(source_root or Path(result.root), result.source)
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(result.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(path)

    def load_entries(self, root: Path, source: str) -> dict:
        path = self._path(root, source).with_suffix(".entries.json")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return data if data.get("schema") == 1 else {}
        except (OSError, TypeError, json.JSONDecodeError):
            return {}

    def save_entries(self, root: Path, source: str, signatures: dict, entries: dict) -> None:
        path = self._path(root, source).with_suffix(".entries.json")
        temporary = path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps({"schema": 1, "signatures": signatures, "entries": entries}, ensure_ascii=False),
            encoding="utf-8",
        )
        temporary.replace(path)

    def clear(self) -> int:
        removed = 0
        for path in self.directory.glob("*.json"):
            path.unlink()
            removed += 1
        return removed
