import json
import tempfile
import unittest
from pathlib import Path

from ets2.database.repository import TemplateRepository


class VehicleCatalogTests(unittest.TestCase):
    def test_builtin_catalog_has_trucks_and_trailers(self):
        repository = TemplateRepository()
        self.assertGreaterEqual(len(repository.trucks), 10)
        self.assertGreaterEqual(len(repository.trailers), 10)
        self.assertEqual(len(repository.templates()), len(repository.trucks) + len(repository.trailers))

    def test_extension_catalog_is_discovered_without_code_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "future_dlc.json"
            path.write_text(json.dumps([{
                "id": "mod.future", "kind": "truck", "manufacturer": "Mod Inc",
                "model": "Future", "name": "Future Truck", "game_path": "vehicle/truck/mod.future",
                "uv_template": "assets/future.png", "preview": "assets/future_preview.png",
                "chassis": ["4x2"], "cabins": ["XL"], "variants": ["v1"],
                "paintjobs": ["base"], "metadata": {"source": "test"},
            }]), encoding="utf-8")
            repository = TemplateRepository(extension_dirs=[Path(directory)])
            self.assertEqual(repository.require("mod.future").metadata["source"], "test")

    def test_duplicate_ids_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            record = [{"id":"scania.s_2016","name":"Duplicate","game_path":"x","uv_template":"x","preview":"x"}]
            (Path(directory) / "duplicate.json").write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Dubbel voertuig-id"):
                TemplateRepository(extension_dirs=[Path(directory)])


if __name__ == "__main__":
    unittest.main()
