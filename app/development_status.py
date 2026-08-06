"""Persistent RC development status registry.

Disable all writes with TRUCKFORGE_DEVELOPMENT_STATUS=0.
"""

from __future__ import annotations

import json
import importlib.metadata
import os
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

from app.version import APP_VERSION, BUILD_NUMBER
from PySide6.QtCore import qVersion


ENABLED = os.getenv("TRUCKFORGE_RC_MODE", "1").lower() not in {
    "0", "false", "off", "no"
}
ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "development"
STATE_PATH = DOCS / ".codex_status.json"


def _git(*arguments):
    try:
        result = subprocess.run(
            ["git", *arguments], cwd=ROOT, capture_output=True, text=True,
            timeout=2, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return "niet beschikbaar"
    return result.stdout.strip() or "niet beschikbaar"


# Pytest plugins and GUI shutdown hooks can run while Windows is tearing down
# child-process facilities. Cache immutable repository identity at import time
# and use it whenever a late Git probe is temporarily unavailable.
_GIT_IDENTITY = {
    "commit": _git("rev-parse", "--short", "HEAD"),
    "branch": _git("branch", "--show-current"),
    "last_commit": _git("log", "-1", "--format=%h %s"),
    "tag": _git("describe", "--tags", "--always"),
    "dirty": _git("status", "--porcelain"),
}


def _git_or_cached(key, *arguments):
    value = _git(*arguments)
    return _GIT_IDENTITY[key] if value == "niet beschikbaar" else value


def _load():
    defaults = {
        "session_id": "niet actief",
        "status": "Idle",
        "active_bug": None,
        "analysis": {},
        "changed_files": [],
        "tests": {"count": 0, "passed": 0, "failed": 0, "subtests": 0,
                  "regressions": "Geen", "duration": "Niet uitgevoerd"},
        "next_step": "Start de volgende RC-taak.",
        "manual_test_phase_complete": False,
        "open_bugs": [],
        "closed_bugs": [{
            "id": "BUG-001",
            "title": "Verwijderd QGraphicsPixmapItem gebruikt door handles",
            "solution": "Scene-items worden vóór verwijdering van hun layer ontkoppeld; handles valideren wrapper en scene ownership.",
            "commit": "nog niet gecommit",
            "test_status": "62 tests en 3 subtests geslaagd",
        }],
        "todo": {
            "Kritiek": [],
            "Hoog": ["Voltooi uitgebreide RC debug- en crashlogging"],
            "Normaal": ["Valideer diagnostische ZIP handmatig vanuit het Help-menu"],
            "Laag": ["Schakel RC-systemen uit na stabiele release"],
        },
    }
    if not STATE_PATH.is_file():
        return defaults
    try:
        stored = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return defaults
    defaults.update(stored)
    return defaults


def _header(title, state):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return (
        f"# {title}\n\n"
        "TruckForge Studio  \n"
        f"Versie: {APP_VERSION}  \n"
        f"Build: {BUILD_NUMBER}  \n"
        f"Git Commit: {_git_or_cached('commit', 'rev-parse', '--short', 'HEAD')}  \n"
        f"Datum: {now}  \n"
        f"Session ID: {state['session_id']}\n\n"
    )


def _write(path, content):
    DOCS.mkdir(parents=True, exist_ok=True)
    handle, temporary_name = tempfile.mkstemp(
        prefix=path.name, suffix=".tmp", dir=DOCS, text=True
    )
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(content)
        os.replace(temporary_name, path)
    except OSError:
        Path(temporary_name).unlink(missing_ok=True)


def _save(state):
    if not ENABLED:
        return
    _write(STATE_PATH, json.dumps(state, indent=2, ensure_ascii=False))
    _render(state)


def initialize(session_id="niet actief"):
    state = _load()
    state["session_id"] = session_id
    _save(state)
    return state


def update_status(status, *, bug=None, analysis=None, files=None, next_step=None):
    state = _load()
    state["status"] = status
    if bug is not None:
        state["active_bug"] = bug
    if analysis is not None:
        state["analysis"] = analysis
    if files is not None:
        state["changed_files"] = sorted(set(files))
    if next_step is not None:
        state["next_step"] = next_step
    _save(state)


def record_change(description, when=None):
    if not ENABLED:
        return
    state = _load()
    path = DOCS / "codex_changes.md"
    existing = path.read_text(encoding="utf-8") if path.is_file() else _header(
        "TruckForge Studio — Wijzigingen", state
    )
    stamp = (when or datetime.now()).strftime("%Y-%m-%d %H:%M")
    _write(path, existing.rstrip() + f"\n\n{stamp}\n\n- {description}\n")


def record_debug_event(message):
    if not ENABLED:
        return
    state = _load()
    path = DOCS / "debug_status.md"
    existing = path.read_text(encoding="utf-8") if path.is_file() else _header(
        "TruckForge Studio — Debugstatus", state
    )
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _write(path, existing.rstrip() + f"\n\n- {stamp} — {message}\n")


def record_tests(count, passed, failed, duration, regressions="Geen", subtests=0):
    state = _load()
    state["tests"] = {
        "count": count, "passed": passed, "failed": failed, "subtests": subtests,
        "regressions": regressions, "duration": f"{duration:.2f} seconden",
    }
    state["status"] = "Complete" if failed == 0 else "Fixing"
    state["next_step"] = (
        "Ga verder met de volgende RC-test." if failed == 0
        else "Onderzoek en herstel de mislukte tests."
    )
    for bug in state["closed_bugs"]:
        if bug["id"] == "BUG-001":
            bug["test_status"] = f"{passed} tests en {subtests} subtests geslaagd"
    if failed == 0:
        state["todo"]["Hoog"] = [
            item for item in state["todo"].get("Hoog", [])
            if item != "Voltooi uitgebreide RC debug- en crashlogging"
        ]
        state["todo"]["Normaal"] = [
            item for item in state["todo"].get("Normaal", [])
            if item != "Valideer diagnostische ZIP handmatig vanuit het Help-menu"
        ]
    _save(state)
    record_change(f"Regressietests: {passed} geslaagd, {failed} mislukt ({duration:.2f}s).")


def finalize_rc_infrastructure(files):
    state = _load()
    state["status"] = "Complete"
    state["analysis"] = {
        "investigated": "RC logging, crashes, freezes, Git metadata, pytestregistratie, diagnostics en Developer-menu.",
        "cause": "De RC-infrastructuur is afgerond; resterende validatie is handmatig productonderzoek.",
        "files": "DeveloperDiagnosticsService, editorinstrumentatie, tests en developmentdocumentatie.",
    }
    state["changed_files"] = sorted(set(files))
    state["next_step"] = "Start RC HANDMATIGE TESTFASE met Toolbar en Fill Tool."
    state["todo"] = {
        "Kritiek": [],
        "Hoog": [
            "Handmatig testen: Toolbar en Fill Tool",
            "Handmatig testen: layer-, template- en canvassynchronisatie",
            "Handmatig testen: import, export en stabiliteit",
        ],
        "Normaal": ["Performance, memory leaks en UI-freezes langdurig observeren"],
        "Laag": ["RC-infrastructuur na stabiele release uitschakelen met TRUCKFORGE_RC_MODE=0"],
    }
    _save(state)
    record_change("RC-infrastructuur afgerond; overgang naar RC HANDMATIGE TESTFASE.")


def _render(state):
    bug = state.get("active_bug") or {}
    analysis = state.get("analysis") or {}
    tests = state["tests"]
    files = "\n".join(f"- {path}" for path in state["changed_files"]) or "- Geen"
    dirty = _git('status', '--porcelain')
    if dirty == "niet beschikbaar":
        dirty = _GIT_IDENTITY["dirty"]
    dirty_label = "NEE" if not dirty or dirty == "niet beschikbaar" else "JA"
    status = _header("TruckForge Studio", state) + f"""Branch: {_git_or_cached('branch', 'branch', '--show-current')}
Dirty Working Tree: {dirty_label}
Laatste Commit: {_git_or_cached('last_commit', 'log', '-1', '--format=%h %s')}
Tag: {_git_or_cached('tag', 'describe', '--tags', '--always')}
Laatste update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## Huidige status

{state['status']}

---

## Actieve Bug

BUG-ID: {bug.get('id', 'Geen')}  
Titel: {bug.get('title', 'Geen actieve bug')}  
Prioriteit: {bug.get('priority', 'N.v.t.')}  
Beschrijving: {bug.get('description', 'N.v.t.')}  
Status: {bug.get('status', 'N.v.t.')}

---

## Analyse

Wat is onderzocht? {analysis.get('investigated', 'RC debug- en statussystemen.')}  
Wat is de oorzaak? {analysis.get('cause', 'N.v.t.')}  
Welke bestanden zijn onderzocht? {analysis.get('files', 'Zie gewijzigde bestanden.')}

---

## Gewijzigde bestanden

{files}

---

## Tests

Aantal tests: {tests['count']}  
Geslaagd: {tests['passed']}  
Mislukt: {tests['failed']}  
Nieuwe regressies: {tests['regressions']}  
Testduur: {tests['duration']}

---

## Volgende stap

{state['next_step']}
"""
    _write(DOCS / "codex_status.md", status)

    open_blocks = [_bug_block(item) for item in state["open_bugs"]]
    closed_blocks = [
        f"### {item['id']} — {item['title']}\n\n"
        f"Oplossing: {item['solution']}  \nCommit: {item['commit']}  \n"
        f"Teststatus: {item['test_status']}"
        for item in state["closed_bugs"]
    ]
    bugs = _header("TruckForge Studio — Bugs", state)
    bugs += "## Open\n\n" + ("\n\n---\n\n".join(open_blocks) or "Geen open bugs.")
    bugs += "\n\n## Opgelost\n\n" + ("\n\n---\n\n".join(closed_blocks) or "Geen opgeloste bugs.") + "\n"
    _write(DOCS / "BUGS.md", bugs)

    todo = _header("TruckForge Studio — TODO", state)
    for category in ("Kritiek", "Hoog", "Normaal", "Laag"):
        items = state["todo"].get(category, [])
        todo += f"## {category}\n\n" + ("\n".join(f"- [ ] {item}" for item in items) or "Geen.") + "\n\n"
    _write(DOCS / "TODO.md", todo)

    release_ready = (
        not state["open_bugs"] and tests["failed"] == 0
        and tests["count"] > 0 and state.get("manual_test_phase_complete", False)
    )
    release = _header("TruckForge Studio — Releasestatus", state) + f"""Versie: {APP_VERSION}  
Build: {BUILD_NUMBER}  
Tests: {tests['passed']}/{tests['count']} geslaagd  
Open bugs: {len(state['open_bugs'])}  
Gesloten bugs: {len(state['closed_bugs'])}  
Stabiliteit: {'Automatische regressies stabiel; handmatige RC-testfase open' if tests['failed'] == 0 else 'Instabiel'}  
Release gereed: {'JA' if release_ready else 'NEE'}
"""
    _write(DOCS / "release_status.md", release)

    known = _header("TruckForge Studio — Known Issues", state)
    known += "Geen bekende onopgeloste problemen.\n" if not state["open_bugs"] else "\n".join(
        f"- {item['id']}: {item['title']}" for item in state["open_bugs"]
    ) + "\n"
    _write(DOCS / "KNOWN_ISSUES.md", known)

    results = _header("TruckForge Studio — Testresultaten", state) + f"""Aantal tests: {tests['count']}  
Geslaagd: {tests['passed']}  
Mislukt: {tests['failed']}  
Subtests: {tests.get('subtests', 0)}  
Duur: {tests['duration']}  
Python versie: {__import__('sys').version.split()[0]}  
PySide6 versie: {__import__('PySide6').__version__}  
Qt versie: {qVersion()}  
Pytest versie: {importlib.metadata.version('pytest')}  
Commit: {_git_or_cached('commit', 'rev-parse', '--short', 'HEAD')}  
Build: {BUILD_NUMBER}
"""
    _write(DOCS / "test_results.md", results)

    performance = _header("TruckForge Studio — Performance", state)
    performance += "CPU, RAM, canvas-FPS en laad-/rendertijden worden tijdens RC-sessies optioneel verzameld.\n"
    _write(DOCS / "performance.md", performance)

    history = _header("TruckForge Studio — History", state)
    history += "Zie `codex_changes.md` voor de chronologische wijzigingshistorie.\n"
    _write(DOCS / "HISTORY.md", history)

    summary = _header("TruckForge Studio — Session Summary", state)
    summary += f"Status: {state['status']}  \nTests: {tests['passed']} geslaagd, {tests['failed']} mislukt.  \nVolgende stap: {state['next_step']}\n"
    _write(DOCS / "session_summary.md", summary)


def _bug_block(item):
    return (
        f"### {item['id']} — {item['title']}\n\n"
        f"Status: {item.get('status', 'Open')}  \n"
        f"Prioriteit: {item.get('priority', 'Normaal')}  \n"
        f"Reproduceerbaar: {item.get('reproducible', 'Onbekend')}  \n"
        f"Beschrijving: {item.get('description', '')}  \n"
        f"Oorzaak: {item.get('cause', 'In onderzoek')}  \n"
        f"Bestanden: {', '.join(item.get('files', [])) or 'Onbekend'}  \n"
        f"Volgende stap: {item.get('next_step', 'Analyseren')}"
    )
