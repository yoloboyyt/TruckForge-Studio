from __future__ import annotations

from dataclasses import dataclass

from editor.project.project import Project


@dataclass(frozen=True, slots=True)
class ExportPlan:
    game_path: str
    paintjob_root: str
    texture_format: str
    compression: str
    mipmaps: bool


class ExportEngine:
    """Builds a validated export plan; format writers consume this contract."""

    def plan(self, project: Project) -> ExportPlan:
        profile = project.metadata.get("export_profile")
        if not profile:
            raise ValueError("Selecteer eerst een truck of trailer.")
        if project.layers.count() == 0:
            raise ValueError("Het project bevat geen exporteerbare lagen.")
        return ExportPlan(**profile)
