from __future__ import annotations

import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path


def sha256_path(path: Path) -> str:
    digest = hashlib.sha256()
    paths = [path] if path.is_file() else sorted(item for item in path.rglob("*") if item.is_file())
    for item in paths:
        if path.is_dir():
            digest.update(item.relative_to(path).as_posix().encode("utf-8"))
        with item.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
    return digest.hexdigest()


def safe_extract_zip(archive: Path, destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.infolist():
            target = (destination / member.filename).resolve()
            if root != target and root not in target.parents:
                raise ValueError(f"Onveilig ZIP-pad geweigerd: {member.filename}")
        bundle.extractall(destination)
    children = [item for item in destination.iterdir() if item.is_dir()]
    files = [item for item in destination.iterdir() if item.is_file()]
    return children[0] if len(children) == 1 and not files else destination


def source_record(name, package, location, fingerprint, license_info, version="", commit=""):
    return {
        "source_name": name,
        "repository_or_package": package,
        "local_location": str(Path(location).resolve()),
        "version": version,
        "commit": commit,
        "package_date": datetime.fromtimestamp(Path(location).stat().st_mtime, timezone.utc).isoformat(),
        "sha256": fingerprint,
        "last_scan": datetime.now(timezone.utc).isoformat(),
        "license": license_info,
    }


def persist_source(settings, key, record):
    records = [item for item in settings.get("external_sources", []) if item.get("key") != key]
    records.append({"key": key, **record})
    settings.set("external_sources", records)


def read_package_metadata(root: Path):
    for name in ("package.json", "pyproject.toml", "version.json"):
        path = root / name
        if path.is_file() and path.suffix == ".json":
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                return str(data.get("version", ""))
            except (OSError, json.JSONDecodeError):
                pass
    return ""
