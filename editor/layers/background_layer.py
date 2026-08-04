from __future__ import annotations

from PySide6.QtGui import QColor, QPixmap

from editor.layers.layer import Layer
from editor.layers.types import LayerType


class BackgroundLayer(Layer):
    """Opaque paint surface underneath a vehicle UV template."""

    def __init__(self, width: int, height: int, color: str = "#ffffff"):
        super().__init__()
        self.type = LayerType.IMAGE
        self.name = "Achtergrond"
        self.width = max(1, width)
        self.height = max(1, height)
        self.pixmap = QPixmap(self.width, self.height)
        self.pixmap.fill(QColor(color))
        self.metadata["role"] = "background"

    @property
    def is_valid(self):
        return not self.pixmap.isNull()
