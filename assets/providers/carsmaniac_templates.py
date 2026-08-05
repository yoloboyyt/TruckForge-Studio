from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from assets.providers.common import persist_source, safe_extract_zip, sha256_path, source_record
from assets.template_library import TemplateMatch


@dataclass(frozen=True, slots=True)
class CarsmaniacTemplateReport:
    source: dict
    templates: int
    exact: tuple[TemplateMatch, ...]
    confirmation_required: tuple[TemplateMatch, ...]
    unmatched: tuple[str, ...]
    duplicates: tuple[str, ...]
    from_cache: bool = False


class CarsmaniacTemplatePackProvider:
    SOURCE_NAME = "Carsmaniac Template Pack"
    EXTENSIONS = {".png", ".psd"}

    def __init__(self, settings, repository, template_service, output_root):
        self.settings = settings
        self.repository = repository
        self.template_service = template_service
        self.output_root = Path(output_root)

    def import_zip(self, archive):
        archive = Path(archive).resolve()
        fingerprint = sha256_path(archive)
        destination = self.output_root / "sources" / fingerprint
        root = safe_extract_zip(archive, destination) if not destination.exists() else self._content_root(destination)
        return self.connect(root, archive.name, fingerprint)

    def connect(self, directory, package_name="Carsmaniac Template Pack", archive_hash=""):
        directory = Path(directory).resolve()
        files = [path for path in sorted(directory.rglob("*")) if path.suffix.lower() in self.EXTENSIONS]
        if not files:
            raise ValueError("Deze map bevat geen PNG- of PSD-templates.")
        fingerprint = archive_hash or sha256_path(directory)
        report_path = self.output_root / "reports" / f"{fingerprint}.json"
        if report_path.is_file():
            report = self._load(report_path, True)
            self._restore_links(report.exact)
            return report
        exact, pending, unmatched, duplicates = [], [], [], []
        seen_hashes = {}
        converted = self.output_root / "converted" / fingerprint
        for path in files:
            digest = self._file_hash(path)
            if digest in seen_hashes:
                duplicates.append(str(path)); continue
            seen_hashes[digest] = path
            usable = self._convert_psd(path, converted) if path.suffix.lower() == ".psd" else path
            matches = self._score(usable, path)
            if not matches: unmatched.append(str(path)); continue
            best = max(match[0] for match in matches)
            winners = [match for score, match in matches if score == best]
            if best == 100 and len(winners) == 1: exact.extend(winners)
            elif best >= 80: pending.extend(winners)
            else: unmatched.append(str(path))
        self._restore_links(exact)
        license_path = next((path for name in ("LICENSE", "LICENSE.md", "README.md")
                             if (path := directory / name).is_file()), None)
        license_info = f"Zie {license_path}" if license_path else "Licentie niet in pakket aangetroffen; templates worden alleen lokaal gekoppeld en niet herverdeeld."
        record = source_record(self.SOURCE_NAME, package_name, directory, fingerprint, license_info)
        record.update({"templates_found": len(files), "exact_linked": len(exact),
                       "confirmation_required": len(pending), "unmatched": len(unmatched),
                       "duplicates": len(duplicates)})
        persist_source(self.settings, f"carsmaniac:{fingerprint}", record)
        paths = list(dict.fromkeys([*self.settings.get("carsmaniac_template_paths", []), str(directory)]))
        self.settings.set("carsmaniac_template_paths", paths)
        report = CarsmaniacTemplateReport(record, len(files), tuple(exact), tuple(pending),
                                           tuple(unmatched), tuple(duplicates))
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(self._dump(report), indent=2, ensure_ascii=False), encoding="utf-8")
        return report

    def check_for_changes(self):
        return tuple(self.connect(path) for path in self.settings.get("carsmaniac_template_paths", [])
                     if Path(path).is_dir())

    def _score(self, usable, original):
        normalized = self._normalize(str(original))
        metadata = self._metadata(original)
        explicit = self._normalize(metadata.get("vehicle_id", ""))
        game = str(metadata.get("game", "")).upper()
        scored = []
        for vehicle in self.repository.templates():
            vehicle_id = self._normalize(vehicle.id)
            alias_match = any(self._normalize(alias) in normalized for alias in
                              (vehicle.id, vehicle.game_path, *vehicle.metadata.get("aliases", [])) if self._normalize(alias))
            if explicit and explicit == vehicle_id:
                score, reason = 100, "Exacte vehicle_id in metadata"
            elif alias_match:
                score, reason = 100, "Exacte interne voertuig-ID of vehicle path"
            else:
                manufacturer = self._normalize(vehicle.manufacturer)
                model = self._normalize(vehicle.model)
                if manufacturer and model and manufacturer in normalized and model in normalized:
                    score = 90 if not game or game == vehicle.game.upper() else 75
                    reason = "Game, merk en model" if score == 90 else "Merk en model, maar game wijkt af"
                else:
                    continue
            confidence = "exact" if score == 100 else "confirmation_required"
            scored.append((score, TemplateMatch(vehicle.id, str(usable), confidence, f"{score}% — {reason}")))
        return scored

    def _restore_links(self, matches):
        for match in matches:
            self.template_service.link_template(match.vehicle_id, match.path)

    @staticmethod
    def _convert_psd(path, output):
        output.mkdir(parents=True, exist_ok=True)
        target = output / f"{path.stem}.png"
        if not target.is_file():
            from psd_tools import PSDImage
            PSDImage.open(path).composite().save(target)
        return target

    @staticmethod
    def _metadata(path):
        sidecar = path.with_suffix(".json")
        try: return json.loads(sidecar.read_text(encoding="utf-8")) if sidecar.is_file() else {}
        except (OSError, json.JSONDecodeError): return {}

    @staticmethod
    def _normalize(value): return re.sub(r"[^a-z0-9]+", "", str(value).casefold())
    @staticmethod
    def _file_hash(path): return hashlib.sha256(path.read_bytes()).hexdigest()
    @staticmethod
    def _content_root(root):
        children = [item for item in root.iterdir() if item.is_dir()]
        return children[0] if len(children) == 1 else root
    @staticmethod
    def _dump(report):
        data = asdict(report); data["exact"] = [asdict(item) for item in report.exact]
        data["confirmation_required"] = [asdict(item) for item in report.confirmation_required]
        return data
    @staticmethod
    def _load(path, cached):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["exact"] = tuple(TemplateMatch(**item) for item in data["exact"])
        data["confirmation_required"] = tuple(TemplateMatch(**item) for item in data["confirmation_required"])
        data["unmatched"] = tuple(data["unmatched"]); data["duplicates"] = tuple(data["duplicates"])
        data["from_cache"] = cached
        return CarsmaniacTemplateReport(**data)
