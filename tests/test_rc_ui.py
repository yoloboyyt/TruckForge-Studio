import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication

from app.context import AppContext
from app.settings import ApplicationSettings
from ets2.database.repository import TemplateRepository
from ui.firstrun import FirstRunSetupDialog
from ui.gametestwizard import GameTestWizard
from ui.validationmatrix import ValidationMatrixDialog


class ReleaseCandidateUITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory(); self.root=Path(self.temporary.name)
        image=QImage(64,32,QImage.Format.Format_ARGB32); image.fill(QColor("white")); template=self.root/"template.png"; image.save(str(template))
        record=[{"id":"rc.truck","kind":"truck","game":"ETS2","name":"RC Truck","game_path":"vehicle/truck/rc.truck","uv_template":str(template),"preview":"","cabins":["cab"],"chassis":["4x2"]}]
        (self.root/"truck_database.json").write_text(json.dumps(record),encoding="utf-8")
        self.context=AppContext(self.root,TemplateRepository(self.root))

    def tearDown(self): self.temporary.cleanup()

    def test_first_run_persists_paths_and_backup_preference(self):
        settings=ApplicationSettings(self.root/"Documents"); dialog=FirstRunSetupDialog(settings)
        dialog.fields["project_directory"].setText(str(self.root/"Projects")); dialog.backups.setChecked(True); dialog.accept()
        self.assertTrue(settings.get("first_run_completed")); self.assertTrue(settings.get("automatic_backups")); self.assertEqual(settings.get("project_directory"),str(self.root/"Projects"))

    def test_manual_game_wizard_contains_all_required_stages(self):
        wizard=GameTestWizard(self.context)
        self.assertEqual(len(wizard.pageIds()),5)
        self.assertEqual(set(wizard.manual.answers),{"paintjob_visible","uv_alignment","cabin_variant","chassis_variant","colors","transparency","thumbnail","crash_free"})
        wizard.close()

    def test_empty_validation_matrix_is_safe(self):
        dialog=ValidationMatrixDialog(self.context.game_validation)
        self.assertEqual(dialog.table.columnCount(),9); dialog.close()


if __name__=="__main__": unittest.main()
