import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from assets.scanner.cache import ScanCache
from assets.scanner.database_writer import DatabaseWriter
from assets.scanner.models import ImportSource
from assets.scanner.scanner import AssetScanner
from assets.scanner.service import AssetImportService
from ui.importwizard import ImportWizard


class ImportWizardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_initial_source_and_location_validation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            service = AssetImportService(
                AssetScanner(), ScanCache(root / "cache"), DatabaseWriter()
            )
            wizard = ImportWizard(
                service, root / "databases", initial_source=ImportSource.ATS
            )

            self.assertEqual(wizard.source_page.source.currentData(), ImportSource.ATS)
            self.assertFalse(wizard.location_page.isComplete())
            wizard.location_page.path.setText(str(root))
            self.assertTrue(wizard.location_page.isComplete())
            wizard.close()


if __name__ == "__main__":
    unittest.main()
