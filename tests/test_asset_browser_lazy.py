import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication

from ets2.database.repository import TemplateRepository
from ui.assetbrowser import AssetBrowser


class AssetBrowserLazyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_list_is_loaded_only_when_shown(self):
        browser = AssetBrowser(TemplateRepository())
        self.assertFalse(browser.is_loaded)
        self.assertEqual(browser.tree.topLevelItemCount(), 0)
        browser.show(); self.app.processEvents()
        self.assertTrue(browser.is_loaded)
        self.assertEqual(browser.tree.topLevelItemCount(), 0)
        browser.set_game("ETS2")
        self.assertGreater(browser.tree.topLevelItemCount(), 0)
        browser.close()

    def test_preview_cache_is_bounded(self):
        browser = AssetBrowser(TemplateRepository())
        with tempfile.TemporaryDirectory() as directory:
            for index in range(browser.CACHE_LIMIT + 5):
                path = Path(directory) / f"{index}.png"
                image = QImage(4, 4, QImage.Format.Format_ARGB32); image.fill(QColor(index, 0, 0)); image.save(str(path))
                self.assertFalse(browser._preview_for(path).isNull())
        self.assertEqual(browser.cache_size, browser.CACHE_LIMIT)


if __name__ == "__main__": unittest.main()
