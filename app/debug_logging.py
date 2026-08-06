"""Central Developer Diagnostics Framework for TruckForge Studio RC builds."""

from __future__ import annotations

import json
import getpass
import logging
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
import traceback
import uuid
import zipfile
from collections import deque
from datetime import datetime
from pathlib import Path

from PySide6 import __version__ as PYSIDE_VERSION
from PySide6.QtCore import QEvent, QObject, QTimer, qVersion
from PySide6.QtGui import QKeySequence

from app.version import APP_VERSION, BUILD_NUMBER
from app.development_status import initialize as initialize_development_status
from app.development_status import record_debug_event
from app.development_status import record_change, record_tests, update_status
from app.development_status import finalize_rc_infrastructure


class _ActionBuffer(logging.Handler):
    def __init__(self):
        super().__init__()
        self.entries = deque(maxlen=50)

    def emit(self, record):
        self.entries.append(self.format(record))


class _CategoryFilter(logging.Filter):
    def __init__(self, category):
        super().__init__()
        self.category = f"[{category}]"

    def filter(self, record):
        return self.category in record.getMessage()


class InputEventLogger(QObject):
    _mouse = {
        QEvent.Type.MouseButtonPress: "Mouse Press",
        QEvent.Type.MouseButtonRelease: "Mouse Release",
        QEvent.Type.MouseButtonDblClick: "Mouse Double Click",
        QEvent.Type.Wheel: "Mouse Wheel",
    }

    def __init__(self, diagnostics):
        super().__init__()
        self.diagnostics = diagnostics
        self._last_move = 0.0

    def eventFilter(self, watched, event):
        event_type = event.type()
        message = self._mouse.get(event_type)
        if message:
            self.diagnostics.action("MUIS", message, widget=type(watched).__name__)
        elif event_type == QEvent.Type.MouseMove:
            now = time.monotonic()
            if now - self._last_move >= 0.25:
                self._last_move = now
                self.diagnostics.action("MUIS", "Mouse Move", widget=type(watched).__name__)
        elif event_type == QEvent.Type.KeyPress:
            key = QKeySequence(event.keyCombination()).toString() or str(event.key())
            self.diagnostics.action("TOETSENBORD", "Key Press", key=key)
        return False


class DeveloperDiagnosticsService:
    FREEZE_SECONDS = 5.0

    def __init__(self, root: Path):
        self.root = Path(root).resolve()
        self.log_dir = self.root / "logs"
        self.reports_dir = self.root / "reports"
        self.session_id = str(uuid.uuid4())
        self.started = datetime.now()
        self.rc_mode = os.getenv("TRUCKFORGE_RC_MODE", "1").lower() not in {
            "0", "false", "off", "no"
        }
        self.enabled = self.rc_mode
        self.context = None
        self.window = None
        self._previous_hook = sys.excepthook
        self._heartbeat = time.monotonic()
        self._freeze_reported = False
        self._stop = threading.Event()
        self._input_filter = InputEventLogger(self)
        self._buffer = _ActionBuffer()
        self._buffer.entries = deque(maxlen=100)
        self._git_cache = {}
        self.logger = logging.getLogger("truckforge.rc")
        self.logger.setLevel(logging.DEBUG)
        self.logger.propagate = False
        self.session_path = None
        self.performance_path = None
        self._session_files = set()
        self._session_handler = None
        self._performance_handler = None
        if self.rc_mode:
            for arguments in (
                ("rev-parse", "--short", "HEAD"),
                ("branch", "--show-current"),
                ("describe", "--tags", "--always"),
                ("status", "--porcelain"),
                ("log", "-1", "--format=%h %s"),
            ):
                self._git_cache[arguments] = self._git_value(*arguments)
        self._configure()

    def _configure(self):
        self._close_file_handlers()
        self.logger.handlers.clear()
        formatter = logging.Formatter(
            "%(asctime)s.%(msecs)03d | %(levelname)-8s | %(message)s",
            "%Y-%m-%d %H:%M:%S",
        )
        self._buffer.setFormatter(formatter)
        self.logger.addHandler(self._buffer)
        if not self.enabled:
            self.logger.disabled = True
            return
        try:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            self.reports_dir.mkdir(parents=True, exist_ok=True)
            stamp = self.started.strftime("%Y-%m-%d_%H-%M-%S_%f")
            self.session_path = self.log_dir / f"session_{stamp}.log"
            self.performance_path = self.log_dir / f"performance_{stamp}.log"
            header = self._log_header()
            self.session_path.write_text(header, encoding="utf-8")
            self.performance_path.write_text(header, encoding="utf-8")
            handler = logging.FileHandler(self.session_path, encoding="utf-8")
            performance = logging.FileHandler(self.performance_path, encoding="utf-8")
        except OSError:
            # Diagnostics are fail-open: an unavailable log disk must never
            # prevent the editor from starting.
            self.enabled = False
            self.logger.disabled = True
            return
        handler.setFormatter(formatter)
        performance.setFormatter(formatter)
        performance.addFilter(_CategoryFilter("PERFORMANCE"))
        self.logger.addHandler(handler)
        self.logger.addHandler(performance)
        self._session_handler = handler
        self._performance_handler = performance
        self._session_files.update((self.session_path, self.performance_path))
        self.logger.disabled = False

    def _close_file_handlers(self):
        for handler in (self._session_handler, self._performance_handler):
            if handler is not None:
                self.logger.removeHandler(handler)
                handler.flush()
                handler.close()
        self._session_handler = None
        self._performance_handler = None

    def _log_header(self):
        project = getattr(getattr(self.context, "project", None), "current", None)
        return (
            "--------------------------------------\n"
            "TruckForge Studio\n"
            f"Session ID: {self.session_id}\n"
            f"Datum: {self.started.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Versie: {APP_VERSION}\n"
            f"Build: {BUILD_NUMBER}\n"
            f"Commit: {self._cached_git('rev-parse', '--short', 'HEAD')}\n"
            f"Branch: {self._cached_git('branch', '--show-current')}\n"
            f"Truck: {getattr(project, 'truck', None)}\n"
            f"Template: {getattr(project, 'template', None)}\n"
            f"Gebruiker: {getpass.getuser()}\n"
            f"RC_MODE: {1 if self.rc_mode else 0}\n"
            "--------------------------------------\n"
        )

    def set_enabled(self, enabled: bool):
        enabled = bool(enabled) and self.rc_mode
        if enabled == self.enabled:
            return
        self.enabled = enabled
        self._configure()
        if enabled:
            self.log_application()
            self.action("SESSION", "Debug Logging Aan")

    def install(self, app):
        initialize_development_status(self.session_id)
        sys.excepthook = self.exception_hook
        app.installEventFilter(self._input_filter)
        timer = QTimer(app)
        timer.setInterval(1000)
        timer.timeout.connect(self._beat)
        timer.start()
        self._timer = timer
        self._thread = threading.Thread(
            target=self._watch_ui, name="ui-freeze-watchdog", daemon=True
        )
        self._thread.start()
        app.aboutToQuit.connect(self.shutdown)
        self.log_application()

    def attach(self, context=None, window=None):
        if context is not None:
            self.context = context
            context.project.projectCreated.connect(
                lambda project: self.action("PROJECT", "Nieuw project", project=project.name)
            )
            context.project.projectOpened.connect(
                lambda project: self.action("PROJECT", "Project geopend", project=project.name)
            )
            context.project.projectClosed.connect(
                lambda: self.action("PROJECT", "Project gesloten")
            )
            context.project.projectSaved.connect(
                lambda project: self.action("PROJECT", "Opslaan", project=project.name)
            )
            context.selection.selectionChanged.connect(self._selection_changed)
        if window is not None:
            self.window = window

    def log_application(self):
        memory = self._memory()
        details = {
            "date": self.started.strftime("%Y-%m-%d"),
            "time": self.started.strftime("%H:%M:%S"),
            "version": APP_VERSION,
            "build": BUILD_NUMBER,
            "git_commit": self._git_commit(),
            "python": sys.version.replace("\n", " "),
            "python_executable": sys.executable,
            "pyside6": PYSIDE_VERSION,
            "qt": qVersion(),
            "windows": platform.platform(),
            "cpu": platform.processor() or os.getenv("PROCESSOR_IDENTIFIER", "onbekend"),
            "ram": memory,
            "gpu": os.getenv("TRUCKFORGE_GPU", "niet beschikbaar"),
            "working_directory": str(Path.cwd()),
            "config_location": str(Path.home() / "Documents" / "TruckForge Studio" / "settings.json"),
            "session_id": self.session_id,
        }
        self.logger.info("=" * 50 + " APPLICATION " + "=" * 50)
        for key, value in details.items():
            self.logger.info("%s=%s", key, value)
        self.action("SESSION", "Application Started")

    def action(self, category: str, message: str, **details):
        if not self.enabled:
            return
        suffix = " ".join(f"{key}={value!r}" for key, value in details.items())
        self.logger.info("[%s] %s%s", category, message, f" | {suffix}" if suffix else "")
        if category in {"SESSION", "PROJECT", "ASSETS", "GAME", "EDITOR"}:
            record_debug_event(f"{category}: {message}")

    @classmethod
    def log(cls, category: str, message: str, **details):
        """The single public logging entry point used by all modules."""
        if _diagnostics is not None:
            error = details.pop("error", None)
            if isinstance(error, BaseException):
                _diagnostics.log_exception(message, error)
            else:
                _diagnostics.action(category, message, **details)

    @classmethod
    def rc_mode_enabled(cls):
        return os.getenv("TRUCKFORGE_RC_MODE", "1").lower() not in {
            "0", "false", "off", "no"
        }

    @classmethod
    def development_status(cls, status, **details):
        if cls.rc_mode_enabled():
            update_status(status, **details)

    @classmethod
    def start_development_session(cls, session_id):
        if cls.rc_mode_enabled():
            initialize_development_status(session_id)

    @classmethod
    def change(cls, description):
        if cls.rc_mode_enabled():
            record_change(description)

    @classmethod
    def test_results(cls, count, passed, failed, duration, regressions="Geen", subtests=0):
        if cls.rc_mode_enabled():
            record_tests(count, passed, failed, duration, regressions, subtests)

    @classmethod
    def finalize_rc(cls, files):
        if cls.rc_mode_enabled():
            finalize_rc_infrastructure(files)

    def warning(self, message: str, **details):
        suffix = " ".join(f"{key}={value!r}" for key, value in details.items())
        self.logger.warning("[WARNINGS] %s%s", message, f" | {suffix}" if suffix else "")

    def log_exception(self, message: str, error: BaseException):
        self.logger.error("[EXCEPTIONS] %s", message, exc_info=(type(error), error, error.__traceback__))

    def exception_hook(self, exc_type, exc_value, exc_traceback):
        self.logger.critical(
            "[CRASHES] Onverwachte exception", exc_info=(exc_type, exc_value, exc_traceback)
        )
        self._write_crash(exc_type, exc_value, exc_traceback)
        self._previous_hook(exc_type, exc_value, exc_traceback)

    def _write_crash(self, exc_type, exc_value, exc_traceback):
        if not self.enabled:
            return
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
        path = self.log_dir / f"crash_{stamp}.log"
        frames = traceback.extract_tb(exc_traceback)
        snapshot = self.snapshot()
        try:
            with path.open("w", encoding="utf-8") as stream:
                stream.write(self._log_header())
                stream.write(f"Exception type: {exc_type.__name__}\n")
                stream.write(f"Exception message: {exc_value}\n")
                if frames:
                    frame = frames[-1]
                    stream.write(f"Bestand: {frame.filename}\nRegel: {frame.lineno}\nFunctie: {frame.name}\n")
                stream.write("\nSTATE\n" + json.dumps(snapshot, indent=2, default=str))
                stream.write("\n\nTRACEBACK\n")
                traceback.print_exception(exc_type, exc_value, exc_traceback, file=stream)
                stream.write("\nLAST 100 ACTIONS\n" + "\n".join(self._buffer.entries))
            self._session_files.add(path)
        except OSError:
            self.logger.error("[CRASHES] Crashbestand kon niet worden geschreven")

    def snapshot(self):
        context, window = self.context, self.window
        project = getattr(getattr(context, "project", None), "current", None)
        selection = getattr(getattr(context, "selection", None), "current", None)
        canvas = getattr(window, "canvas", None)
        layers = project.layers.count() if project is not None else 0
        size = project.metadata.get("canvas_size") if project is not None else None
        tool = getattr(getattr(context, "tools", None), "current", None)
        return {
            "session_id": self.session_id,
            "version": APP_VERSION,
            "build": BUILD_NUMBER,
            "commit": self._cached_git("rev-parse", "--short", "HEAD"),
            "branch": self._cached_git("branch", "--show-current"),
            "tag": self._cached_git("describe", "--tags", "--always"),
            "dirty_working_tree": self._cached_git("status", "--porcelain") not in {
                "", "niet beschikbaar"
            },
            "python": sys.version,
            "pyside6": PYSIDE_VERSION,
            "qt": qVersion(),
            "windows": platform.platform(),
            "active_tool": type(tool).__name__ if tool else None,
            "active_project": getattr(project, "name", None),
            "active_truck": getattr(project, "truck", None),
            "active_trailer": getattr(project, "vehicle_id", None) if getattr(project, "vehicle_kind", None) == "trailer" else None,
            "active_template": getattr(project, "template", None),
            "layer_count": layers,
            "selected_layer": getattr(selection, "name", None),
            "zoom": getattr(getattr(canvas, "viewport", None), "current_zoom", None),
            "canvas_size": size,
        }

    def export_report(self, destination: Path | None = None):
        if not self.enabled:
            return None
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        destination = Path(destination or self.reports_dir / f"diagnostics_{stamp}.zip")
        information = self.reports_dir / "diagnostic_info.json"
        information.write_text(json.dumps(self.snapshot(), indent=2, default=str), encoding="utf-8")
        with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in self.log_dir.glob("*.log"):
                archive.write(path, path.name)
            for path in (self.root / "docs" / "development").glob("*.md"):
                archive.write(path, f"development/{path.name}")
            archive.write(information, information.name)
        information.unlink(missing_ok=True)
        self.action("SESSION", "Diagnostisch rapport geëxporteerd", path=str(destination))
        return destination

    def archive_current_session(self):
        if not self.enabled:
            return None
        self.action("SESSION", "Current Session Archived")
        summary = self._write_session_summary()
        self._close_file_handlers()
        paths = set(self._session_files)
        paths.add(summary)
        destination = self._archive_paths(paths, "session")
        self._session_files.clear()
        self.started = datetime.now()
        self._configure()
        self.action("SESSION", "Session Continued After Archive")
        return destination

    def start_new_test_session(self):
        if not self.enabled:
            return None
        self.action("SESSION", "Test Session Ended")
        summary = self._write_session_summary()
        self._close_file_handlers()
        paths = set(self._session_files)
        paths.add(summary)
        destination = self._archive_paths(paths, "session")
        self.session_id = str(uuid.uuid4())
        self.started = datetime.now()
        self._session_files.clear()
        self._buffer.entries.clear()
        self._reset_session_documents()
        initialize_development_status(self.session_id)
        self._configure()
        self.log_application()
        self.action("SESSION", "New Test Session Started")
        return destination

    def clear_session_logs(self):
        if not self.enabled:
            return None
        self._close_file_handlers()
        paths = set(self.log_dir.glob("session_*.log"))
        paths.update(self.log_dir.glob("performance_*.log"))
        destination = self._archive_paths(paths, "session_logs")
        self._session_files.clear()
        self.started = datetime.now()
        self._configure()
        self.log_application()
        return destination

    def clear_crash_logs(self):
        if not self.enabled:
            return None
        return self._archive_paths(set(self.log_dir.glob("crash_*.log")), "crash_logs")

    def clear_diagnostics(self):
        if not self.enabled:
            return None
        return self._archive_paths(set(self.reports_dir.glob("*")), "diagnostics")

    def clear_all_rc_logs(self):
        if not self.enabled:
            return None
        self._close_file_handlers()
        paths = {path for path in self.log_dir.iterdir() if path.name != "archive"}
        paths.update(self.reports_dir.glob("*"))
        destination = self._archive_paths(paths, "all_rc_logs")
        self.session_id = str(uuid.uuid4())
        self.started = datetime.now()
        self._session_files.clear()
        self._buffer.entries.clear()
        self._reset_session_documents()
        initialize_development_status(self.session_id)
        self._configure()
        self.log_application()
        return destination

    def permanently_delete_archived_logs(self):
        archive = (self.log_dir / "archive").resolve()
        log_root = self.log_dir.resolve()
        if archive.parent != log_root or not archive.is_dir():
            return False
        shutil.rmtree(archive)
        return True

    def _archive_paths(self, paths, category):
        paths = [path for path in paths if path.exists()]
        if not paths:
            return None
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
        destination = self.log_dir / "archive" / stamp / category
        destination.mkdir(parents=True, exist_ok=False)
        for path in paths:
            target = destination / path.name
            path.replace(target)
        return destination.parent

    def _write_session_summary(self):
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
        path = self.log_dir / f"session_summary_{stamp}.md"
        snapshot = self.snapshot()
        content = self._log_header() + "\n# Session Summary\n\n"
        content += f"Started: {self.started.isoformat()}\n\nEnded: {datetime.now().isoformat()}\n\n"
        bug_references = sorted({
            word.strip(".,:;()[]") for entry in self._buffer.entries
            for word in entry.split() if word.startswith("BUG-")
        })
        content += f"BUG references: {', '.join(bug_references) if bug_references else 'Geen'}\n\n"
        content += "```json\n" + json.dumps(snapshot, indent=2, default=str) + "\n```\n"
        path.write_text(content, encoding="utf-8")
        development = self.root / "docs" / "development" / "session_summary.md"
        development.parent.mkdir(parents=True, exist_ok=True)
        development.write_text(content, encoding="utf-8")
        return path

    def _reset_session_documents(self):
        debug_status = self.root / "docs" / "development" / "debug_status.md"
        debug_status.parent.mkdir(parents=True, exist_ok=True)
        debug_status.write_text(
            self._log_header() + "\n# Debug Status\n\nNieuwe testsessie gestart.\n",
            encoding="utf-8",
        )

    def _selection_changed(self):
        layer = getattr(getattr(self.context, "selection", None), "current", None)
        self.action("CANVAS", "Selection Changed", layer=getattr(layer, "name", None))

    def _beat(self):
        self._heartbeat = time.monotonic()
        self._freeze_reported = False

    def _watch_ui(self):
        while not self._stop.wait(1.0):
            delay = time.monotonic() - self._heartbeat
            if self.enabled and delay > self.FREEZE_SECONDS and not self._freeze_reported:
                self._freeze_reported = True
                self.warning("UI Freeze vermoed", seconds=round(delay, 1))

    def shutdown(self):
        self.action("SESSION", "Application Stopped")
        self._stop.set()

    def _git_commit(self):
        return self._git_value("rev-parse", "--short", "HEAD")

    def _cached_git(self, *arguments):
        """Return startup-cached Git data; crash reporting never spawns Git."""
        return self._git_cache.get(tuple(arguments), "niet beschikbaar")

    def _git_value(self, *arguments):
        try:
            completed = subprocess.run(
                ["git", *arguments], cwd=self.root,
                capture_output=True, text=True, timeout=2, check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return self._git_cache.get(tuple(arguments), "niet beschikbaar")
        value = completed.stdout.strip()
        if value or tuple(arguments) == ("status", "--porcelain"):
            return value
        return self._git_cache.get(tuple(arguments), "niet beschikbaar")

    def git_information(self):
        dirty = self._git_value("status", "--porcelain")
        return {
            "available": self._git_commit() != "niet beschikbaar",
            "branch": self._git_value("branch", "--show-current"),
            "commit": self._git_commit(),
            "tag": self._git_value("describe", "--tags", "--always"),
            "dirty": bool(dirty and dirty != "niet beschikbaar"),
            "last_commit": self._git_value("log", "-1", "--format=%h %s"),
        }

    def build_information(self):
        return {
            "version": APP_VERSION,
            "build": BUILD_NUMBER,
            "python": sys.version.split()[0],
            "pyside6": PYSIDE_VERSION,
            "qt": qVersion(),
            "windows": platform.platform(),
        }

    @staticmethod
    def _memory():
        try:
            import psutil
        except ImportError:
            return "niet beschikbaar"
        return f"{psutil.virtual_memory().total / (1024 ** 3):.1f} GiB"


_diagnostics: DeveloperDiagnosticsService | None = None


def initialize_debug_logging(root: Path):
    global _diagnostics
    if _diagnostics is None:
        _diagnostics = DeveloperDiagnosticsService(root)
        # Install immediately so failures between service creation and Qt
        # application construction still produce a cached crash snapshot.
        sys.excepthook = _diagnostics.exception_hook
    return _diagnostics


def diagnostics():
    return _diagnostics
