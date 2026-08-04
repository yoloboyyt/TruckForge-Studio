import json
import os
import tempfile
import unittest
import zipfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication

from app.context import AppContext
from editor.engine.save_service import ProjectSaveService
from ets2.database.repository import TemplateRepository


class SCSExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        template = self.root / "template.png"
        image = QImage(128, 64, QImage.Format.Format_ARGB32)
        image.fill(QColor("white"))
        self.assertTrue(image.save(str(template)))
        database = [{
            "id": "test.truck", "kind": "truck", "game": "ETS2",
            "name": "Test Truck", "game_path": "vehicle/truck/test.truck",
            "uv_template": str(template), "preview": "",
        }]
        (self.root / "truck_database.json").write_text(
            json.dumps(database), encoding="utf-8"
        )
        catalog = TemplateRepository(self.root)
        self.context = AppContext(project_root=self.root, catalog=catalog)
        self.project = self.context.editor_workflow.select_vehicle("test.truck").project
        self.project.name = "Golden Test Skin"

    def tearDown(self):
        self.temporary.cleanup()

    def test_ctrl_save_pipeline_writes_project_dds_and_validated_scs(self):
        service = ProjectSaveService(self.context.project, documents=self.root / "Documents")
        result = service.save(self.project)

        self.assertTrue(result.project_file.is_file())
        self.assertTrue(result.export.archive.is_file())
        with zipfile.ZipFile(result.export.archive) as archive:
            names = set(archive.namelist())
            dds_name = next(name for name in names if name.endswith(".dds"))
            tobj_name = next(name for name in names if name.endswith(".tobj"))
            mat_name = next(name for name in names if name.endswith(".mat"))
            self.assertEqual(archive.read(dds_name)[:4], b"DDS ")
            self.assertIn(dds_name.encode(), archive.read(tobj_name))
            self.assertIn(tobj_name.encode(), archive.read(mat_name))
            self.assertIn("manifest.sii", names)
            self.assertTrue(any(name.startswith("def/vehicle/truck/") for name in names))

    def test_auto_export_replaces_mod_in_configured_directory(self):
        mod_directory = self.root / "custom_mod"
        self.project.metadata["auto_export"] = True
        self.project.metadata["mod_directory"] = str(mod_directory)
        service = ProjectSaveService(self.context.project, documents=self.root / "Documents")

        first = service.save(self.project)
        second = service.save(self.project)

        self.assertEqual(first.installed_mod, second.installed_mod)
        self.assertTrue(second.installed_mod.is_file())
        backups = list((self.root / "Documents" / "TruckForge Studio" / "Backups").rglob("*.backup.zip"))
        self.assertTrue(backups)


if __name__ == "__main__":
    unittest.main()
