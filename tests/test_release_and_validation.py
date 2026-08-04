import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication

from app.context import AppContext
from app.settings import ApplicationSettings
from app.version import VERSION_INFO
from editor.engine.save_service import ProjectSaveService
from ets2.database.repository import TemplateRepository
from integrations.scs.packer import SCSPackerAdapter, SCSPackerError
from validation.game_validation import GameValidationService
from assets.scanner.cache import ScanCache
from assets.scanner.database_writer import DatabaseWriter
from assets.scanner.models import ImportSource
from assets.scanner.scanner import AssetScanner
from assets.scanner.service import AssetImportService


class ReleaseAndValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def _context(self, kind="truck", game="ETS2"):
        template = self.root / f"{kind}_{game}.png"
        image = QImage(64, 32, QImage.Format.Format_ARGB32)
        image.fill(QColor("white"))
        image.save(str(template))
        vehicle_id = f"test.{kind}.{game.lower()}"
        record = [{
            "id": vehicle_id, "kind": kind, "game": game,
            "name": vehicle_id, "game_path": f"vehicle/{kind}/{vehicle_id}",
            "uv_template": str(template), "preview": "",
            "chassis": ["base"], "cabins": ["standard"],
            "variants": ["default"], "paintjobs": ["skin"],
        }]
        filename = "trailer_database.json" if kind == "trailer" else "truck_database.json"
        (self.root / filename).write_text(json.dumps(record), encoding="utf-8")
        context = AppContext(self.root, TemplateRepository(self.root))
        project = context.editor_workflow.select_vehicle(vehicle_id).project
        project.name = f"Regression {kind} {game}"
        return context, project

    def test_central_release_version_and_project_metadata_match(self):
        context, project = self._context()
        self.assertEqual(VERSION_INFO.product_name, "TruckForge Studio")
        self.assertEqual(VERSION_INFO.version, "1.1.0")
        self.assertEqual(VERSION_INFO.release_channel, "RC1")
        self.assertEqual(VERSION_INFO.build, "20260804.2")
        self.assertEqual(project.version, VERSION_INFO.version)
        self.assertEqual(project.metadata["build_number"], VERSION_INFO.build)

    def test_legacy_projects_are_discovered_without_moving_them(self):
        legacy = self.root / "ETS2 AI Skin Studio" / "Projects" / "old.ets2skin"
        legacy.parent.mkdir(parents=True)
        legacy.write_text("{}", encoding="utf-8")
        settings = ApplicationSettings(self.root)
        self.assertEqual(settings.legacy_projects(), (legacy,))
        self.assertTrue(legacy.is_file())
        self.assertFalse((self.root / "TruckForge Studio" / "Projects" / "old.ets2skin").exists())

    def test_official_packer_adapter_reports_missing_tool_and_uses_cli_contract(self):
        missing = SCSPackerAdapter(self.root / "missing.exe")
        with self.assertRaisesRegex(SCSPackerError, "niet gevonden"):
            missing.extract(self.root / "base.scs", self.root / "out")
        executable = self.root / "scs_packer.exe"
        executable.write_bytes(b"test")
        adapter = SCSPackerAdapter(executable)
        completed = type("Completed", (), {"returncode": 0, "stdout": "", "stderr": ""})()
        with patch("integrations.scs.packer.subprocess.run", return_value=completed) as run:
            adapter.extract(self.root / "base.scs", self.root / "out")
        self.assertEqual(run.call_args.args[0][1], "extract")
        self.assertIn("-root", run.call_args.args[0])

    def test_packed_game_installation_is_extracted_before_scanning(self):
        installation = self.root / "game"
        installation.mkdir()
        (installation / "base.scs").write_bytes(b"SCS archive fixture")

        class FakePacker:
            available = True

            def extract(self, archive, destination):
                definition = destination / "def/vehicle/truck/test.hashfs/chassis/base.sii"
                definition.parent.mkdir(parents=True, exist_ok=True)
                definition.write_text("truck_chassis: .base {}", encoding="utf-8")

        service = AssetImportService(
            AssetScanner(), ScanCache(self.root / "cache"), DatabaseWriter(), FakePacker()
        )
        result = service.scan(installation, ImportSource.ETS2, use_cache=False)
        self.assertEqual(result.truck_count, 1)
        self.assertEqual(result.vehicles[0].id, "test.hashfs")

    def test_ets2_truck_and_trailer_export_regressions_and_ats_preparation(self):
        for kind, game in (("truck", "ETS2"), ("trailer", "ETS2"), ("truck", "ATS")):
            with self.subTest(kind=kind, game=game):
                child = self.root / f"{kind}_{game}"
                child.mkdir()
                original = self.root
                self.root = child
                try:
                    context, project = self._context(kind, game)
                    service = ProjectSaveService(context.project, documents=child / "Documents")
                    result = service.save(project)
                    self.assertTrue(result.export.archive.is_file())
                    self.assertIn(f"def/vehicle/{'trailer_owned' if kind == 'trailer' else 'truck'}/", "\n".join(result.export.files))
                finally:
                    self.root = original

    def test_game_ready_requires_a_new_clean_game_log(self):
        context, project = self._context()
        documents = self.root / "Documents"
        settings = ApplicationSettings(documents)
        save = ProjectSaveService(context.project, documents=documents)
        validator = GameValidationService(save, settings, documents)
        first = validator.test_mod(project)
        self.assertFalse(first.game_ready)
        log = documents / "Euro Truck Simulator 2" / "game.log.txt"
        log.write_text("00:00:00.000 : TruckForge test loaded", encoding="utf-8")
        os.utime(log, (first.installed_mod.stat().st_mtime + 2,) * 2)
        second = validator.test_mod(project)
        self.assertFalse(second.game_ready)
        confirmations = {
            "paintjob_visible": True, "uv_alignment": True,
            "cabin_variant": True, "chassis_variant": True,
            "colors": True, "transparency": True,
            "thumbnail": True, "crash_free": True,
        }
        record = validator.certify(
            project, second, confirmations, "1.58.1", "standard", "base",
            "base-1.58", project.template, "official-game-assets",
        )
        self.assertEqual(record["status"], "Game-ready")
        self.assertTrue(record["signature"])
        self.assertEqual(validator.matrix()[0]["status"], "Game-ready")
        Path(project.template).write_bytes(b"changed")
        self.assertEqual(validator.matrix()[0]["status"], "Verouderd na wijziging")
        log.write_text("<ERROR> test.truck.ets2 missing tobj", encoding="utf-8")
        os.utime(log, (second.installed_mod.stat().st_mtime + 2,) * 2)
        third = validator.test_mod(project)
        self.assertFalse(third.game_ready)
        self.assertTrue(third.errors)


if __name__ == "__main__":
    unittest.main()
