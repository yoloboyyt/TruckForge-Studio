from __future__ import annotations

import importlib.util
from pathlib import Path

from plugins.api import PluginRegistry


class PluginLoader:
    def __init__(self, registry: PluginRegistry, directory: Path | None = None):
        self.registry = registry
        self.directory = directory or Path(__file__).parent

    def load_all(self) -> list[str]:
        loaded = []
        for path in self.directory.glob("*/plugin.py"):
            spec = importlib.util.spec_from_file_location(f"ets2_skin_plugin_{path.parent.name}", path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
                module.register(self.registry); loaded.append(path.parent.name)
        return loaded
