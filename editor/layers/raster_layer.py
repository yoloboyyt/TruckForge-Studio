from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from editor.layers.layer import Layer
from editor.layers.types import LayerType


class RasterLayer(Layer):
    """Editable transparent bitmap created inside the editor."""

    def __init__(self, width: int, height: int, name: str = "Nieuwe laag"):
        super().__init__()
        self.type = LayerType.IMAGE
        self.name = name
        self.width = max(1, int(width))
        self.height = max(1, int(height))
        self.pixmap = QPixmap(self.width, self.height)
        self.pixmap.fill(Qt.GlobalColor.transparent)
        self.metadata["role"] = "paint"

    @property
    def is_valid(self):
        return not self.pixmap.isNull()
