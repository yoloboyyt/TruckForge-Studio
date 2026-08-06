import logging
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeyEvent

from app.developer_diagnostics import DeveloperDiagnosticsService


class DeveloperDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.previous = os.environ.get("TRUCKFORGE_RC_MODE")

    def tearDown(self):
        logger = logging.getLogger("truckforge.rc")
        for handler in tuple(logger.handlers):
            handler.close()
        logger.handlers.clear()
        if self.previous is None:
            os.environ.pop("TRUCKFORGE_RC_MODE", None)
        else:
            os.environ["TRUCKFORGE_RC_MODE"] = self.previous
        self.temporary.cleanup()

    def test_session_log_and_report_are_created_in_rc_mode(self):
        os.environ["TRUCKFORGE_RC_MODE"] = "1"
        service = DeveloperDiagnosticsService(self.root)
        service.action("SESSION", "Application Started")
        report = service.export_report()

        self.assertTrue(service.session_path.is_file())
        self.assertEqual(report.parent, self.root / "reports")
        with zipfile.ZipFile(report) as archive:
            self.assertIn(service.session_path.name, archive.namelist())
            self.assertIn("diagnostic_info.json", archive.namelist())

    def test_log_files_have_session_header_and_separate_performance_output(self):
        os.environ["TRUCKFORGE_RC_MODE"] = "1"
        service = DeveloperDiagnosticsService(self.root)
        service.action("PERFORMANCE", "Renderduur", milliseconds=4.2)

        session = service.session_path.read_text(encoding="utf-8")
        performance = service.performance_path.read_text(encoding="utf-8")
        for expected in ("TruckForge Studio", "Session ID:", "Versie:", "Build:",
                         "Commit:", "Branch:", "Gebruiker:", "RC_MODE: 1"):
            self.assertIn(expected, session)
        self.assertIn("[PERFORMANCE] Renderduur", performance)

    def test_start_new_session_archives_old_files_and_rotates_session_id(self):
        os.environ["TRUCKFORGE_RC_MODE"] = "1"
        service = DeveloperDiagnosticsService(self.root)
        old_id = service.session_id
        old_session = service.session_path
        old_performance = service.performance_path
        service.action("PERFORMANCE", "Renderduur", milliseconds=1)

        archive = service.start_new_test_session()

        self.assertNotEqual(service.session_id, old_id)
        self.assertFalse(old_session.exists())
        self.assertFalse(old_performance.exists())
        self.assertTrue((archive / "session" / old_session.name).is_file())
        self.assertTrue((archive / "session" / old_performance.name).is_file())
        self.assertTrue(any((archive / "session").glob("session_summary_*.md")))
        self.assertTrue(service.session_path.is_file())
        self.assertIn(service.session_id, service.session_path.read_text(encoding="utf-8"))

    def test_clear_crash_and_diagnostics_archives_without_deleting(self):
        os.environ["TRUCKFORGE_RC_MODE"] = "1"
        service = DeveloperDiagnosticsService(self.root)
        crash = service.log_dir / "crash_fixture.log"
        diagnostic = service.reports_dir / "diagnostics_fixture.zip"
        crash.write_text("crash", encoding="utf-8")
        diagnostic.write_text("report", encoding="utf-8")

        crash_archive = service.clear_crash_logs()
        diagnostic_archive = service.clear_diagnostics()

        self.assertFalse(crash.exists())
        self.assertFalse(diagnostic.exists())
        self.assertTrue((crash_archive / "crash_logs" / crash.name).is_file())
        self.assertTrue((diagnostic_archive / "diagnostics" / diagnostic.name).is_file())

    def test_archives_are_only_deleted_by_explicit_permanent_operation(self):
        os.environ["TRUCKFORGE_RC_MODE"] = "1"
        service = DeveloperDiagnosticsService(self.root)
        crash = service.log_dir / "crash_fixture.log"
        crash.write_text("crash", encoding="utf-8")
        archive = service.clear_crash_logs()
        self.assertTrue(archive.is_dir())

        self.assertTrue(service.permanently_delete_archived_logs())
        self.assertFalse((service.log_dir / "archive").exists())

    def test_rc_mode_off_creates_no_diagnostic_directories(self):
        os.environ["TRUCKFORGE_RC_MODE"] = "0"
        service = DeveloperDiagnosticsService(self.root)
        service.action("SESSION", "ignored")
        service.action("PERFORMANCE", "ignored", milliseconds=1)
        error = RuntimeError("ignored")
        service._write_crash(RuntimeError, error, None)
        report = service.export_report()
        status_path = Path(__file__).resolve().parents[1] / "docs" / "development" / "codex_status.md"
        before = status_path.read_bytes()
        DeveloperDiagnosticsService.development_status("Building")

        self.assertFalse(service.enabled)
        self.assertIsNone(report)
        self.assertEqual(status_path.read_bytes(), before)
        self.assertFalse((self.root / "logs").exists())
        self.assertFalse((self.root / "reports").exists())

    def test_rc_mode_is_the_single_menu_and_service_switch(self):
        os.environ["TRUCKFORGE_RC_MODE"] = "0"
        self.assertFalse(DeveloperDiagnosticsService.rc_mode_enabled())
        os.environ["TRUCKFORGE_RC_MODE"] = "1"
        self.assertTrue(DeveloperDiagnosticsService.rc_mode_enabled())

    def test_crash_snapshot_uses_session_cached_git_metadata(self):
        os.environ["TRUCKFORGE_RC_MODE"] = "1"
        service = DeveloperDiagnosticsService(self.root)
        service._git_cache.update({
            ("rev-parse", "--short", "HEAD"): "abc1234",
            ("branch", "--show-current"): "rc-test",
            ("describe", "--tags", "--always"): "v1.1.0-rc1",
            ("status", "--porcelain"): " M editor/core/canvas.py",
        })
        with patch.object(service, "_git_value", side_effect=AssertionError("Git spawned")):
            snapshot = service.snapshot()

        self.assertEqual(snapshot["commit"], "abc1234")
        self.assertEqual(snapshot["branch"], "rc-test")
        self.assertEqual(snapshot["tag"], "v1.1.0-rc1")
        self.assertTrue(snapshot["dirty_working_tree"])

    def test_keyboard_event_logging_does_not_crash_on_qkeycombination(self):
        os.environ["TRUCKFORGE_RC_MODE"] = "1"
        service = DeveloperDiagnosticsService(self.root)
        event = QKeyEvent(
            QEvent.Type.KeyPress, Qt.Key.Key_S, Qt.KeyboardModifier.ControlModifier
        )

        self.assertFalse(service._input_filter.eventFilter(object(), event))


if __name__ == "__main__":
    unittest.main()
