from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from assets.scanner.models import ScanResult


class DatabaseWriter:
    FILENAMES = {
        "trucks": "truck_database.json",
        "trailers": "trailer_database.json",
        "templates": "template_database.json",
        "paintjobs": "paintjob_database.json",
        "materials": "material_database.json",
    }

    def write(self, result: ScanResult, output_directory: Path) -> dict[str, Path]:
        output_directory.mkdir(parents=True, exist_ok=True)
        existing = [output_directory / name for name in self.FILENAMES.values() if (output_directory / name).is_file()]
        if existing:
            backup = output_directory / "Backups" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            backup.mkdir(parents=True, exist_ok=True)
            for path in existing:
                shutil.copy2(path, backup / path.name)
        datasets = {
            "trucks": [vehicle_record(item, result.root) for item in result.vehicles if item.kind == "truck"],
            "trailers": [vehicle_record(item, result.root) for item in result.vehicles if item.kind == "trailer"],
            "templates": [vars_compatible(item) for item in result.templates],
            "paintjobs": [vars_compatible(item) for item in result.paintjobs],
            "materials": [vars_compatible(item) for item in result.materials],
        }
        written = {}
        for key, records in datasets.items():
            path = output_directory / self.FILENAMES[key]
            temporary = path.with_suffix(".tmp")
            temporary.write_text(json.dumps({"schema_version": 1, "source": result.root, "records": records}, indent=2, ensure_ascii=False), encoding="utf-8")
            temporary.replace(path); written[key] = path
        return written


def vars_compatible(instance):
    from dataclasses import asdict
    return asdict(instance)


def vehicle_record(vehicle, source_root):
    record = vars_compatible(vehicle)
    record["name"] = vehicle.model or vehicle.id
    record["variants"] = [vehicle.variant] if vehicle.variant else []
    for field in ("uv_template", "preview"):
        value = record.get(field)
        if value and not Path(value).is_absolute():
            record[field] = str((Path(source_root) / value).resolve())
    return record
