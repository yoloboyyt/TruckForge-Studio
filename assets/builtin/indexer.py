from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image


ATTRIBUTION = (
    "ETS2 and ATS template packs created by Carsmaniac.\n"
    "Used with permission.\n"
    "Carsmaniac retains ownership of the original template assets."
)


class BuiltinTemplateIndexer:
    INDEX_VERSION = 1
    IGNORED_NAMES = {"thumbs.db", "desktop.ini", ".ds_store"}
    TEMP_SUFFIXES = {".tmp", ".temp", ".bak", ".cache"}
    DOCUMENT_NAMES = {"missing parts.txt", "included trailers.txt", "info and links.txt"}
    TRAILER_TOKENS = {
        "trailer", "feldbinder", "kassbohrer", "kässbohrer", "kogel", "kögel", "krone",
        "lode king", "schmitz", "schwarzmüller", "tirsan", "wielton", "box", "tank",
        "dumper", "hopper", "flatbed", "dry bulk", "chip van", "drop deck", "silo",
    }
    ACCESSORY_TOKENS = {"accessory", "accessories", "mirror", "sideskirt", "bumper", "grill", "sunshield", "fender"}
    CABIN_TOKENS = {"cabin", "cab", "sleeper", "day cab", "high roof", "low roof"}
    VARIANT_TOKENS = {"variant", "alternate", "alt uv", "paintable", "exclusive"}

    def scan_and_stage(self, game, source, destination):
        game = game.upper(); source = Path(source).resolve(); destination = Path(destination)
        if game not in {"ETS2", "ATS"}: raise ValueError(f"Ongeldige game: {game}")
        if not source.is_dir(): raise FileNotFoundError(f"Templatebron ontbreekt: {source}")
        files_root = destination / game.lower() / "files"; files_root.mkdir(parents=True, exist_ok=True)
        records, ignored, hashes, used_ids = [], Counter(), {}, set()
        scan_time = datetime.now(timezone.utc).isoformat()
        package_date = datetime.fromtimestamp(source.stat().st_mtime, timezone.utc).isoformat()
        for path in sorted(source.rglob("*"), key=lambda item: unicodedata.normalize("NFC", item.as_posix()).casefold()):
            if path.is_dir(): continue
            relative = path.relative_to(source)
            reason = self._ignore_reason(relative, path)
            if reason: ignored[reason] += 1; continue
            try:
                digest = self._sha256(path)
            except OSError:
                ignored["onleesbaar_of_onedrive_only"] += 1; continue
            suffix = path.suffix.lower()
            if suffix == ".png" and not self._valid_png(path): ignored["corrupte_png"] += 1; continue
            if suffix == ".psd" and not self._valid_psd(path): ignored["corrupte_psd"] += 1; continue
            normalized_relative = Path(*[unicodedata.normalize("NFC", part) for part in relative.parts])
            classification = self.classify(normalized_relative)
            identifier = self._identifier(game, normalized_relative, digest, used_ids)
            duplicate_of = hashes.get(digest, ""); hashes.setdefault(digest, identifier)
            resource_relative = Path("templates") / game.lower() / "files" / normalized_relative
            target = files_root / normalized_relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists(): shutil.copy2(path, target)
            vehicle_name = unicodedata.normalize("NFC", relative.parts[0]) if relative.parts else path.stem
            record = {
                "index_version": self.INDEX_VERSION, "game": game, "source": "Carsmaniac",
                "vehicle_type": "trailer" if "trailer" in classification else "truck" if "truck" in classification or "cabin" in classification else "asset",
                "manufacturer": self._manufacturer(vehicle_name), "model": vehicle_name,
                "cabin": self._named_part(normalized_relative, self.CABIN_TOKENS), "chassis": "",
                "variant": self._named_part(normalized_relative, self.VARIANT_TOKENS), "accessory_category": self._named_part(normalized_relative, self.ACCESSORY_TOKENS),
                "original_filename": path.name, "original_relative_source": relative.as_posix(),
                "normalized_name": unicodedata.normalize("NFC", path.name), "internal_identifier": identifier,
                "resource_path": resource_relative.as_posix(), "file_type": suffix.lstrip("."),
                "file_size": path.stat().st_size, "sha256": digest, "classification": classification,
                "source_package_date": package_date, "scan_time": scan_time, "attribution": ATTRIBUTION,
                "link_status": "duplicate" if duplicate_of else "unmatched", "confidence_score": 0,
                "duplicate_of": duplicate_of,
            }
            records.append(record)
        records.sort(key=lambda item: item["internal_identifier"])
        payload = {"index_version": self.INDEX_VERSION, "game": game, "source": "Carsmaniac",
                   "attribution": ATTRIBUTION, "records": records, "ignored": dict(sorted(ignored.items()))}
        index_path = destination / game.lower() / "index.json"; index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        (destination / game.lower() / "ATTRIBUTION.txt").write_text(ATTRIBUTION + "\n", encoding="utf-8")
        return payload

    def _ignore_reason(self, relative, path):
        parts = relative.parts
        if any(part == "__MACOSX" for part in parts): return "__MACOSX"
        if path.name.startswith("._"): return "macos_resourcefork"
        if path.name.casefold() in self.IGNORED_NAMES: return "os_metadata"
        if path.suffix.casefold() in self.TEMP_SUFFIXES or "cache" in (part.casefold() for part in parts): return "tijdelijk_of_cache"
        try:
            if path.stat().st_size == 0: return "nul_bytes"
        except OSError: return "onleesbaar_of_onedrive_only"
        return ""

    def classify(self, relative):
        text = unicodedata.normalize("NFC", relative.as_posix()).casefold(); name = relative.name.casefold()
        if name in self.DOCUMENT_NAMES: return "missing_parts_information" if name == "missing parts.txt" else "documentation"
        if relative.suffix.lower() == ".txt": return "documentation"
        if relative.suffix.lower() == ".psd": return "psd_source"
        if any(token in text for token in self.ACCESSORY_TOKENS): return "accessory_template"
        trailer = any(token in text for token in self.TRAILER_TOKENS)
        if any(token in text for token in self.CABIN_TOKENS): return "cabin_template"
        if any(token in text for token in self.VARIANT_TOKENS): return "trailer_variant" if trailer else "truck_variant"
        if "body" in text and trailer: return "trailer_body"
        if any(token in name for token in ("preview", "thumbnail", "icon")): return "preview"
        if relative.suffix.lower() in {".png", ".dds"}: return "full_trailer_template" if trailer else "full_truck_template"
        return "unknown"

    @staticmethod
    def _valid_png(path):
        try:
            with Image.open(path) as image: image.verify()
            return True
        except Exception: return False

    @staticmethod
    def _valid_psd(path):
        try:
            with path.open("rb") as stream: return stream.read(4) == b"8BPS"
        except OSError: return False

    @staticmethod
    def _sha256(path):
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""): digest.update(block)
        return digest.hexdigest()

    @staticmethod
    def _identifier(game, relative, digest, used):
        normalized = unicodedata.normalize("NFC", relative.with_suffix("").as_posix()).casefold()
        slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", normalized).encode("ascii", "ignore").decode()).strip("-") or "asset"
        identifier = f"{game.lower()}-{slug}-{digest[:10]}"; counter = 2; candidate = identifier
        while candidate in used: candidate = f"{identifier}-{counter}"; counter += 1
        used.add(candidate); return candidate

    @staticmethod
    def _manufacturer(vehicle_name): return re.split(r"[ _-]", vehicle_name, maxsplit=1)[0]
    @staticmethod
    def _named_part(relative, tokens):
        return next((part for part in relative.parts if any(token in part.casefold() for token in tokens)), "")
