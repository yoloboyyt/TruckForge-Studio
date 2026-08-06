"""Automatic RC test-status integration for the complete pytest suite."""

import time
import uuid

from app.developer_diagnostics import DeveloperDiagnosticsService


_results = {"passed": 0, "failed": 0, "subtests": 0}


def pytest_sessionstart(session):
    _results.update(passed=0, failed=0, subtests=0)
    DeveloperDiagnosticsService.start_development_session(str(uuid.uuid4()))
    session.config._truckforge_started = time.monotonic()
    DeveloperDiagnosticsService.development_status(
        "Testing", next_step="Wacht op de resultaten van de regressietests."
    )


def pytest_runtest_logreport(report):
    if report.when != "call":
        return
    if hasattr(report, "context"):
        _results["subtests"] += 1
        return
    if report.passed:
        _results["passed"] += 1
    elif report.failed:
        _results["failed"] += 1


def pytest_sessionfinish(session, exitstatus):
    duration = time.monotonic() - session.config._truckforge_started
    passed = _results["passed"]
    failed = _results["failed"]
    DeveloperDiagnosticsService.test_results(
        passed + failed, passed, failed, duration,
        "Geen" if failed == 0 else f"{failed} mislukte test(s)",
        _results["subtests"],
    )
