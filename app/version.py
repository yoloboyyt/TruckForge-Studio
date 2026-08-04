from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class VersionInfo:
    product_name: str
    version: str
    build: str
    schema_version: int

    @property
    def display(self) -> str:
        return f"{self.product_name} {self.version} — Build {self.build}"


def load_version() -> VersionInfo:
    path = Path(__file__).with_name("version.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    return VersionInfo(**data)


VERSION_INFO = load_version()
PRODUCT_NAME = VERSION_INFO.product_name
APP_VERSION = VERSION_INFO.version
BUILD_NUMBER = VERSION_INFO.build
