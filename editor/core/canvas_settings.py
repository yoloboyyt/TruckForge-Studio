from dataclasses import dataclass, field

from PySide6.QtGui import QColor


@dataclass(slots=True)
class CanvasSettings:
    """Presentation settings for a document canvas; no document pixel state."""

    workspace_color: QColor = field(default_factory=lambda: QColor("#202328"))
    checker_light: QColor = field(default_factory=lambda: QColor("#d6d7d9"))
    checker_dark: QColor = field(default_factory=lambda: QColor("#b8babd"))
    checker_size: int = 16
