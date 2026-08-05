from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path


class BuiltinTemplateIntegration:
    """Creates a user-cache catalog pointing at immutable packaged resources."""

    def __init__(self, resources, repository, output):
        self.resources = resources; self.repository = repository; self.output = Path(output)

    def materialize(self):
        if not self.resources.available: return {"exact": 0, "review": 0, "unmatched": 0}
        records = {"truck": [], "trailer": []}; exact = review = unmatched = 0
        for game in ("ETS2", "ATS"):
            entries = self.resources.load_index(game).get("records", [])
            candidates = [item for item in entries if item["file_type"] == "png" and item["classification"] in
                          ("full_truck_template", "full_trailer_template", "cabin_template", "truck_variant", "trailer_variant")]
            grouped = {}
            for entry in candidates: grouped.setdefault(entry["model"], []).append(entry)
            for model, templates in grouped.items():
                matches = self._matches(game, model)
                if len(matches) == 1 and matches[0][0] == 100:
                    vehicle = matches[0][1]; template = self._preferred(templates)
                    records[vehicle.kind].append(self._record(vehicle, template)); exact += 1
                elif matches and matches[0][0] >= 80: review += 1
                else:
                    template = self._preferred(templates)
                    kind = "trailer" if template["vehicle_type"] == "trailer" else "truck"
                    records[kind].append(self._standalone(game, model, kind, template)); unmatched += 1
        self.output.mkdir(parents=True, exist_ok=True)
        for kind in ("truck", "trailer"):
            (self.output / f"{kind}_database.json").write_text(
                json.dumps({"schema_version": 1, "records": records[kind]}, indent=2, ensure_ascii=False), encoding="utf-8"
            )
        return {"exact": exact, "review": review, "unmatched": unmatched}

    def _matches(self, game, model):
        target = self._normalize(model); scored = []
        for vehicle in self.repository.templates():
            if vehicle.game.upper() != game: continue
            identity_values = (vehicle.id, vehicle.name, *vehicle.metadata.get("aliases", []))
            normalized = {self._normalize(value) for value in (*identity_values, vehicle.model) if value}
            exact_values = {self._normalize(value) for value in identity_values if value}
            if target in exact_values or len(target) >= 3 and target == self._normalize(vehicle.model): scored.append((100, vehicle))
            elif len(target) >= 5 and any(target in value or value in target for value in normalized if len(value) >= 5):
                scored.append((85, vehicle))
        return sorted(scored, key=lambda item: (-item[0], item[1].id))

    def _record(self, vehicle, template):
        return {"id": vehicle.id, "kind": vehicle.kind, "game": vehicle.game, "name": vehicle.name,
                "manufacturer": vehicle.manufacturer, "model": vehicle.model, "game_path": vehicle.game_path,
                "uv_template": str(self.resources.resolve(template["resource_path"])), "preview": "",
                "metadata": {"source_format": "builtin_carsmaniac", "template_source": "Built-in Carsmaniac",
                             "template_priority": 60, "confidence_score": 100, "read_only": True,
                             "resource_identifier": template["internal_identifier"], "sha256": template["sha256"]}}

    def _standalone(self, game, model, kind, template):
        identifier = f"carsmaniac.{game.lower()}.{template['internal_identifier']}"
        return {"id": identifier, "kind": kind, "game": game, "name": model,
                "manufacturer": template["manufacturer"], "model": model,
                "game_path": f"template-only/{game.lower()}/{template['internal_identifier']}",
                "uv_template": str(self.resources.resolve(template["resource_path"])), "preview": "",
                "metadata": {"source_format": "builtin_carsmaniac", "template_source": "Built-in Carsmaniac",
                             "template_priority": 60, "confidence_score": 100, "read_only": True,
                             "template_only": True, "export_vehicle_id_unresolved": True,
                             "resource_identifier": template["internal_identifier"], "sha256": template["sha256"]}}

    @staticmethod
    def _preferred(templates):
        return sorted(templates, key=lambda item: (
            item["classification"] != "full_truck_template" and item["classification"] != "full_trailer_template",
            -item["file_size"], item["internal_identifier"]))[0]

    @staticmethod
    def _normalize(value):
        value = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode().casefold()
        return re.sub(r"[^a-z0-9]+", "", value)
