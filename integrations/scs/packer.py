from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


class SCSPackerError(RuntimeError):
    pass


class SCSPackerAdapter:
    """Isolates the official SCS Game Archive Packer command-line contract."""

    def __init__(self, executable: str | Path | None = None, project_root: Path | None = None):
        self.configured = Path(executable).expanduser() if executable else None
        self.project_root = Path(project_root).resolve() if project_root else None

    def detect(self) -> Path | None:
        candidates = [self.configured]
        environment = os.environ.get("SCS_PACKER")
        if environment:
            candidates.append(Path(environment))
        found = shutil.which("scs_packer") or shutil.which("scs_packer.exe")
        if found:
            candidates.append(Path(found))
        if self.project_root:
            candidates.extend((
                self.project_root / "tools" / "scs_packer.exe",
                self.project_root / "tools" / "scs_packer",
            ))
        return next((path.resolve() for path in candidates if path and path.is_file()), None)

    @property
    def available(self) -> bool:
        return self.detect() is not None

    def extract(self, archive: Path, destination: Path) -> None:
        destination.mkdir(parents=True, exist_ok=True)
        self._run(("extract", str(archive), "-root", str(destination)))

    def create(self, source: Path, archive: Path) -> None:
        archive.parent.mkdir(parents=True, exist_ok=True)
        self._run(("create", str(archive), "-root", str(source)))

    def _run(self, arguments) -> None:
        executable = self.detect()
        if executable is None:
            raise SCSPackerError(
                "Officiële SCS Game Archive Packer niet gevonden. "
                "Stel het pad in via Instellingen → Asset Manager."
            )
        process = subprocess.run(
            [str(executable), *arguments], capture_output=True, text=True, check=False
        )
        if process.returncode:
            details = (process.stderr or process.stdout).strip()
            raise SCSPackerError(f"SCS Game Archive Packer mislukt: {details}")
