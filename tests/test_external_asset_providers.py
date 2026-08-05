import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from assets.providers import CarsmaniacTemplatePackProvider, PaintJobPackerProvider
from assets.scanner.cache import ScanCache
from assets.scanner.database_writer import DatabaseWriter
from assets.scanner.scanner import AssetScanner
from assets.scanner.service import AssetImportService
from assets.template_library import TemplateLibraryService
from ets2.database.repository import TemplateRepository


class MemorySettings:
    def __init__(self): self.data = {}
    def get(self, key, default=None): return self.data.get(key, default)
    def set(self, key, value): self.data[key] = value


class ExternalAssetProviderTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(); self.root = Path(self.temporary.name)
        self.database = self.root / "database"; self.database.mkdir()
        records = [
            {"id":"internal.volvo.fh","kind":"truck","game":"ETS2","name":"Volvo FH","manufacturer":"Volvo","model":"FH","game_path":"vehicle/truck/internal.volvo.fh","uv_template":"","preview":""},
            {"id":"scania.s","kind":"truck","game":"ETS2","name":"Scania S","manufacturer":"Scania","model":"S","game_path":"vehicle/truck/scania.s","uv_template":"","preview":""},
        ]
        (self.database / "truck_database.json").write_text(json.dumps(records), encoding="utf-8")
        self.settings = MemorySettings(); self.repository = TemplateRepository(self.database)
        self.templates = TemplateLibraryService(self.settings, self.repository, self.root / "links")
        self.carsmaniac = CarsmaniacTemplatePackProvider(self.settings, self.repository, self.templates, self.root / "carsmaniac")

    def tearDown(self): self.temporary.cleanup()

    def test_paintjob_packer_imports_vehicle_definitions_without_templates(self):
        source = self.root / "paintjob-packer"; source.mkdir()
        (source / "vehicle.json").write_text(json.dumps({
            "name":"Example Truck", "path":"example.truck", "type":"truck",
            "cabins":[{"name":"High"}], "chassis":["6x4"], "truck": True,
        }), encoding="utf-8")
        importer = AssetImportService(AssetScanner(), ScanCache(self.root / "cache"), DatabaseWriter())
        provider = PaintJobPackerProvider(self.settings, importer, self.root / "pjp-output")

        report = provider.connect(source)

        self.assertEqual(report.vehicles, 1)
        generated = json.loads((self.root / "pjp-output/database/truck_database.json").read_text(encoding="utf-8"))
        self.assertEqual(generated["records"][0]["id"], "example.truck")
        self.assertEqual(generated["records"][0]["uv_template"], "")
        self.assertEqual(self.repository.require("scania.s").name, "Scania S")

    def test_zip_import_exact_match_duplicates_and_provenance(self):
        archive = self.root / "pack.zip"
        with zipfile.ZipFile(archive, "w") as bundle:
            bundle.writestr("pack/scania.s.png", b"same-template")
            bundle.writestr("pack/copy-scania.s.png", b"same-template")
            bundle.writestr("pack/scania.s.json", json.dumps({"vehicle_id":"scania.s", "game":"ETS2"}))

        report = self.carsmaniac.import_zip(archive)

        self.assertEqual(report.templates, 2)
        self.assertEqual(len(report.exact), 1)
        self.assertEqual(len(report.duplicates), 1)
        self.assertEqual(report.source["repository_or_package"], "pack.zip")
        self.assertEqual(len(report.source["sha256"]), 64)
        self.assertTrue(any(item["key"].startswith("carsmaniac:") for item in self.settings.get("external_sources")))

    def test_probable_match_requires_confirmation_and_is_not_linked(self):
        source = self.root / "probable"; source.mkdir(); (source / "volvo_fh_template.png").write_bytes(b"png")

        report = self.carsmaniac.connect(source)

        self.assertEqual(len(report.exact), 0)
        self.assertEqual(len(report.confirmation_required), 1)
        self.assertIn("90%", report.confirmation_required[0].reason)
        self.assertEqual(self.repository.require("internal.volvo.fh").uv_template, "")

    def test_png_and_psd_are_detected_and_psd_is_converted(self):
        source = self.root / "mixed"; source.mkdir()
        (source / "scania.s.png").write_bytes(b"png")
        psd = source / "internal.volvo.fh.psd"; psd.write_bytes(b"fake psd")
        converted = self.root / "converted.png"; converted.write_bytes(b"png")

        with patch.object(CarsmaniacTemplatePackProvider, "_convert_psd", return_value=converted):
            report = self.carsmaniac.connect(source)

        self.assertEqual(report.templates, 2)
        self.assertEqual(len(report.exact), 2)

    def test_unsafe_zip_is_rejected(self):
        archive = self.root / "unsafe.zip"
        with zipfile.ZipFile(archive, "w") as bundle: bundle.writestr("../outside.png", b"bad")
        with self.assertRaisesRegex(ValueError, "Onveilig ZIP-pad"):
            self.carsmaniac.import_zip(archive)


if __name__ == "__main__": unittest.main()
