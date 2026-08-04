import json
import tempfile
import unittest
from pathlib import Path

from assets.scanner.cache import ScanCache
from assets.scanner.database_writer import DatabaseWriter
from assets.scanner.models import ImportSource
from assets.scanner.scanner import AssetScanner
from assets.scanner.service import AssetImportService


class AssetScannerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.cache = ScanCache(self.root / ".cache")
        self.service = AssetImportService(AssetScanner(), self.cache, DatabaseWriter())

    def tearDown(self):
        self.temporary.cleanup()

    def _write(self, relative, content=b""):
        path = self.root / relative; path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8")); return path

    def test_scans_scs_def_relationships_and_generates_databases(self):
        self._write("def/vehicle/truck/mod.alpha/cabin/high.sii", 'truck_cabin: .high {}')
        self._write("def/vehicle/truck/mod.alpha/chassis/6x4.sii", 'truck_chassis: .six {}')
        self._write("def/vehicle/truck/mod.alpha/paint_job/gold.sii", 'paint_job_mask: "/vehicle/truck/upgrade/paintjob/gold.dds"\nsuitable_for[]: "high.mod.alpha.cabin"')
        self._write("vehicle/truck/mod.alpha/gold_template.dds", b"DDS ")
        self._write("material/paint.mat", 'texture: "/vehicle/truck/mod.alpha/gold.tobj"')
        result = self.service.scan(self.root, ImportSource.UNPACKED_ASSETS)
        self.assertEqual(result.truck_count, 1)
        vehicle = result.vehicles[0]
        self.assertEqual(vehicle.id, "mod.alpha")
        self.assertIn("6x4", vehicle.chassis); self.assertIn("high", vehicle.cabins); self.assertIn("gold", vehicle.paintjobs)
        self.assertEqual(result.paintjobs[0].masks, ["/vehicle/truck/upgrade/paintjob/gold.dds"])
        written = self.service.generate_databases(result, self.root / "generated")
        self.assertEqual(set(written), {"trucks", "trailers", "templates", "paintjobs", "materials"})
        self.assertEqual(json.loads(written["trucks"].read_text(encoding="utf-8"))["records"][0]["id"], "mod.alpha")

    def test_second_scan_uses_cache(self):
        self._write("def/vehicle/trailer_owned/mod.box/chassis/base.sii", "trailer_chassis: .base {}")
        self.assertFalse(self.service.scan(self.root, ImportSource.ASSET_FOLDER).from_cache)
        self.assertTrue(self.service.scan(self.root, ImportSource.ASSET_FOLDER).from_cache)

    def test_changed_scan_reuses_unchanged_file_results(self):
        first = self._write("vehicle/truck/mod.alpha/alpha_template.dds", b"DDS A")
        self._write("vehicle/truck/mod.beta/beta_template.dds", b"DDS B")
        self.service.scan(self.root, ImportSource.ASSET_FOLDER)
        first.write_bytes(b"DDS A changed")
        updates = []

        result = self.service.scan(
            self.root, ImportSource.ASSET_FOLDER, progress=updates.append
        )

        self.assertFalse(result.from_cache)
        self.assertEqual(updates[-1]["changed"], 1)
        self.assertEqual(updates[-1]["reused"], 1)

    def test_imports_paint_job_packer_project_without_copying_implementation(self):
        project = {
            "save_data_version": 2,
            "mod_info": {"game": "ets", "mod_name": "Test"},
            "paint_jobs": [{"paint_job_name": "Gold", "internal_name": "gold", "trucks": {"scs/scania.s_2016": ["High Roof"]}, "trailers": ["scs/scs.box"], "truck_mods": {}, "trailer_mods": [], "advanced": {}}],
        }
        path = self._write("example.pjpproject", json.dumps(project))
        result = self.service.scan(path, ImportSource.PAINT_JOB_PACKER, use_cache=False)
        self.assertEqual(result.truck_count, 1); self.assertEqual(result.trailer_count, 1)
        self.assertEqual({item.vehicle_id for item in result.paintjobs}, {"scania.s_2016", "scs.box"})


if __name__ == "__main__": unittest.main()
