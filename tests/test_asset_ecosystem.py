import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication

from assets.catalog_service import AssetCatalogService
from ets2.database.repository import TemplateRepository
from ui.assetbrowser import AssetBrowser


class AssetEcosystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.base = self.root / "base"
        self.imported = self.root / "imported"
        self.base.mkdir()
        self.imported.mkdir()
        base_record = {
            "id": "scania.s", "kind": "truck", "game": "ETS2",
            "name": "Scania S", "game_path": "vehicle/truck/scania.s",
            "uv_template": "missing.png", "preview": "",
            "paintjobs": ["base"],
        }
        (self.base / "truck_database.json").write_text(
            json.dumps([base_record]), encoding="utf-8"
        )

    def tearDown(self):
        self.temporary.cleanup()

    def test_missing_template_is_explicit_and_does_not_activate_vehicle(self):
        repository = TemplateRepository(self.base)
        browser = AssetBrowser(repository, self.root)
        activated = []
        browser.vehicleActivated.connect(activated.append)
        browser.set_game("ETS2")
        item = browser.tree.topLevelItem(0).child(0)
        browser.tree.setCurrentItem(item)
        browser._item_clicked(item, 0)

        self.assertIn("UV-template ontbreekt", browser.details.text())
        self.assertFalse(browser.loose_button.isHidden())
        self.assertEqual(activated, [])

    def test_scanned_record_links_real_template_without_code_change(self):
        template = self.imported / "scania.png"
        image = QImage(64, 32, QImage.Format.Format_ARGB32)
        image.fill(QColor("white"))
        self.assertTrue(image.save(str(template)))
        imported_record = {
            "id": "scania.s", "kind": "truck", "game": "ETS2",
            "name": "scania.s", "game_path": "vehicle/truck/scania.s",
            "uv_template": str(template), "preview": "",
            "metadata": {"source_format": "scs_def"},
        }
        (self.imported / "truck_database.json").write_text(
            json.dumps({"records": [imported_record]}), encoding="utf-8"
        )
        repository = TemplateRepository(self.base, (self.imported,))
        vehicle = repository.require("scania.s")
        status = AssetCatalogService(repository, self.root).statuses()

        self.assertEqual(vehicle.uv_template, str(template))
        self.assertEqual(next(item for item in status if item.name == "Templates").installed, 1)


if __name__ == "__main__":
    unittest.main()
