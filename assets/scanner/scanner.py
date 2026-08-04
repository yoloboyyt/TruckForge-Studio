from __future__ import annotations

import json
import os
import re
from pathlib import Path

from assets.scanner.models import (
    ImportSource, MaterialAsset, PaintjobAsset, ScanResult, TemplateAsset,
    VehicleAsset, relative_posix,
)


class ScanCancelled(RuntimeError):
    """Raised when a caller safely interrupts an asset scan."""


class AssetScanner:
    """Scans extracted SCS assets and compatible JSON projects without hardcoded vehicles."""

    EXTENSIONS = {".dds", ".png", ".jpg", ".jpeg", ".mat", ".tobj", ".sii", ".sui", ".json", ".pjpproject"}
    IMAGE_EXTENSIONS = {".dds", ".png", ".jpg", ".jpeg"}
    TEXT_EXTENSIONS = {".mat", ".sii", ".sui"}
    MAX_TEXT_SIZE = 4 * 1024 * 1024
    QUOTED_PATH = re.compile(r'"([^"\r\n]+\.(?:dds|tobj|mat))"', re.IGNORECASE)
    MASK = re.compile(r"paint_job_mask\s*:\s*\"([^\"]+)\"", re.IGNORECASE)
    SUITABLE = re.compile(r"suitable_for\[\]\s*:\s*\"([^\"]+)\"", re.IGNORECASE)

    def scan(self, root: Path, source: ImportSource, fingerprint: str, progress=None, cancelled=None) -> ScanResult:
        root = root.resolve()
        result = ScanResult(str(root), source.value, fingerprint)
        if root.is_file():
            self._scan_file(root, root.parent, source, result)
        else:
            for directory, names, files in os.walk(root):
                names[:] = sorted(name for name in names if not name.startswith(".") and name not in {"__pycache__", "node_modules"})
                for name in sorted(files):
                    if cancelled and cancelled():
                        raise ScanCancelled("Assetscan geannuleerd.")
                    path = Path(directory) / name
                    if path.suffix.lower() in self.EXTENSIONS or name.lower() == "manifest.sii":
                        self._scan_file(path, root, source, result)
                        if progress:
                            progress({"step":"Bestanden analyseren","files":result.files_scanned,"vehicles":len(result.vehicles),"templates":len(result.templates),"warnings":len(result.warnings)})
        self._finalize(result)
        return result

    def scan_incremental(self, root, source, fingerprint, signatures, cached, progress=None, cancelled=None):
        root = Path(root).resolve()
        old_signatures = cached.get("signatures", {})
        old_entries = cached.get("entries", {})
        entries = {}
        changed = 0
        for relative, signature in signatures.items():
            if cancelled and cancelled():
                raise ScanCancelled("Assetscan geannuleerd.")
            if old_signatures.get(relative) == signature and relative in old_entries:
                entries[relative] = old_entries[relative]
            else:
                partial = ScanResult(str(root), source.value, fingerprint)
                self._scan_file(root / relative, root, source, partial)
                entries[relative] = partial.to_dict()
                changed += 1
            if progress:
                progress({"step": "Bestanden incrementeel analyseren", "files": len(entries),
                          "vehicles": 0, "templates": 0, "warnings": 0,
                          "changed": changed, "reused": len(entries) - changed})
        result = ScanResult(str(root), source.value, fingerprint)
        for data in entries.values():
            partial = ScanResult.from_dict(data)
            result.files_scanned += partial.files_scanned
            for field in ("vehicles", "templates", "paintjobs", "materials", "previews", "manifests", "warnings"):
                getattr(result, field).extend(getattr(partial, field))
        self._finalize(result)
        return result, entries

    def _scan_file(self, path: Path, root: Path, source: ImportSource, result: ScanResult):
        result.files_scanned += 1
        relative = relative_posix(path, root) if path != root else path.name
        suffix = path.suffix.lower()
        if path.name.lower() == "manifest.sii":
            result.manifests.append(relative)
        if suffix in (".json", ".pjpproject"):
            self._scan_json(path, relative, source, result)
        if suffix in self.IMAGE_EXTENSIONS:
            self._scan_image(relative, suffix, result)
        if suffix in (".mat", ".tobj"):
            text = self._read_text(path) if suffix == ".mat" else ""
            result.materials.append(MaterialAsset(relative, relative, suffix[1:], self.QUOTED_PATH.findall(text)))
        if suffix in (".sii", ".sui"):
            self._scan_definition(path, relative, result)

    def _scan_json(self, path: Path, relative: str, source: ImportSource, result: ScanResult):
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            result.warnings.append(f"Ongeldige JSON overgeslagen: {relative} ({error})")
            return
        if not isinstance(data, dict):
            return
        if path.suffix.lower() == ".pjpproject" or "paint_jobs" in data and "mod_info" in data:
            self._scan_pjp_project(data, relative, result)
            return
        if {"name", "path", "type"} <= data.keys() and ("cabins" in data or "truck" in data):
            game = self._game_from_path(relative, source)
            kind = "trailer" if data.get("trailer") or data.get("type") == "trailer_owned" else "truck"
            identifier = str(data["path"])
            result.vehicles.append(VehicleAsset(
                id=identifier, kind=kind, game=game,
                manufacturer=str(data.get("mod_author") or ("SCS Software" if not data.get("mod") else "")),
                model=str(data["name"]), variant="alternate_uv" if data.get("alt_uv") else "",
                cabins=[str(cabin.get("name", cabin.get("designation", ""))) for cabin in data.get("cabins", [])],
                game_path=f"vehicle/{data['type']}/{identifier}",
                paintjobs=["separate_cabins"] if data.get("separate_paint_jobs") else ["shared"],
                metadata={"source_format": "vehicle_json", "source_file": relative, "accessories": data.get("accessories", {}), "format_version": data.get("format_version")},
            ))

    def _scan_pjp_project(self, data: dict, relative: str, result: ScanResult):
        game = str(data.get("mod_info", {}).get("game", "ets")).upper().replace("ETS", "ETS2")
        for job in data.get("paint_jobs", []):
            job_id = str(job.get("internal_name") or job.get("paint_job_name") or "paintjob")
            vehicle_groups = (("truck", job.get("trucks", {})), ("truck", job.get("truck_mods", {})), ("trailer", job.get("trailers", [])), ("trailer", job.get("trailer_mods", [])))
            for kind, vehicles in vehicle_groups:
                iterable = vehicles.keys() if isinstance(vehicles, dict) else vehicles
                for vehicle_ref in iterable:
                    vehicle_id = str(vehicle_ref).split("/")[-1]
                    result.paintjobs.append(PaintjobAsset(job_id, vehicle_id, relative, metadata={"project": data.get("mod_info", {}), "advanced": job.get("advanced", {})}))
                    if not any(vehicle.id == vehicle_id for vehicle in result.vehicles):
                        cabins = list(vehicles.get(vehicle_ref, [])) if isinstance(vehicles, dict) else []
                        result.vehicles.append(VehicleAsset(vehicle_id, kind, game, model=vehicle_id, cabins=cabins, game_path=f"vehicle/{'truck' if kind == 'truck' else 'trailer_owned'}/{vehicle_id}", paintjobs=[job_id], metadata={"source_format": "pjpproject"}))

    def _scan_image(self, relative: str, suffix: str, result: ScanResult):
        lower = relative.lower()
        role = "preview" if any(token in lower for token in ("preview", "icon", "mod-manager", "image.jpg")) else "uv_template" if any(token in lower for token in ("template", "uv", "paintjob", "paint_job")) else "texture"
        vehicle_id = self._vehicle_from_path(relative)[1] or ""
        if role == "preview":
            result.previews.append(relative)
        if role in ("preview", "uv_template"):
            result.templates.append(TemplateAsset(relative, vehicle_id, relative, suffix[1:], role))

    def _scan_definition(self, path: Path, relative: str, result: ScanResult):
        text = self._read_text(path)
        if not text:
            return
        kind, vehicle_id = self._vehicle_from_path(relative)
        if vehicle_id:
            vehicle = self._get_or_create_vehicle(result, vehicle_id, kind)
            parts = relative.lower().split("/")
            if "chassis" in parts and path.stem not in vehicle.chassis: vehicle.chassis.append(path.stem)
            if "cabin" in parts and path.stem not in vehicle.cabins: vehicle.cabins.append(path.stem)
            if "paint_job" in parts or "paintjob" in parts:
                masks = self.MASK.findall(text); suitable = self.SUITABLE.findall(text)
                result.paintjobs.append(PaintjobAsset(path.stem, vehicle_id, relative, masks, suitable))
                if path.stem not in vehicle.paintjobs: vehicle.paintjobs.append(path.stem)
        if path.suffix.lower() == ".mat":
            result.materials.append(MaterialAsset(relative, relative, "mat", self.QUOTED_PATH.findall(text)))

    def _get_or_create_vehicle(self, result: ScanResult, vehicle_id: str, kind: str):
        for vehicle in result.vehicles:
            if vehicle.id == vehicle_id and vehicle.kind == kind:
                return vehicle
        manufacturer, _, model = vehicle_id.partition(".")
        vehicle = VehicleAsset(vehicle_id, kind, self._game_from_path(result.root, ImportSource(result.source)), manufacturer.title(), model or vehicle_id, game_path=f"vehicle/{'truck' if kind == 'truck' else 'trailer_owned'}/{vehicle_id}", metadata={"source_format": "scs_def"})
        result.vehicles.append(vehicle)
        return vehicle

    @staticmethod
    def _vehicle_from_path(relative: str):
        parts = relative.replace("\\", "/").split("/")
        for token, kind in (("truck", "truck"), ("trailer_owned", "trailer")):
            if token in parts:
                index = parts.index(token)
                if index + 1 < len(parts): return kind, parts[index + 1]
        return "", ""

    @staticmethod
    def _game_from_path(path: str, source: ImportSource):
        lower = str(path).lower()
        if source == ImportSource.ATS or "/ats/" in lower.replace("\\", "/"): return "ATS"
        return "ETS2"

    def _read_text(self, path: Path):
        try:
            if path.stat().st_size > self.MAX_TEXT_SIZE: return ""
            return path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            return ""

    @staticmethod
    def _finalize(result: ScanResult):
        unique = {}
        for vehicle in result.vehicles:
            key = (vehicle.game, vehicle.kind, vehicle.id)
            if key not in unique:
                unique[key] = vehicle
            else:
                existing = unique[key]
                existing.chassis = sorted(set(existing.chassis + vehicle.chassis))
                existing.cabins = sorted(set(existing.cabins + vehicle.cabins))
                existing.paintjobs = sorted(set(existing.paintjobs + vehicle.paintjobs))
                existing.metadata.update(vehicle.metadata)
        result.vehicles = sorted(unique.values(), key=lambda item: (item.game, item.kind, item.id))
        for vehicle in result.vehicles:
            matching = [item for item in result.templates if item.vehicle_id == vehicle.id]
            uv = next((item.path for item in matching if item.role == "uv_template"), "")
            preview = next((item.path for item in matching if item.role == "preview"), "")
            vehicle.uv_template = vehicle.uv_template or uv
            vehicle.preview = vehicle.preview or preview
