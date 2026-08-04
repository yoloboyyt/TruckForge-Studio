from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QPixmap

from editor.layers.layer import Layer
from editor.layers.types import LayerType


class TemplateLayer(Layer):

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, filename: str):

        super().__init__()

        self.type = LayerType.TEMPLATE

        self.name = "UV Template"

        self.filename = filename

        self.pixmap = QPixmap(filename)

        self.width = self.pixmap.width()

        self.height = self.pixmap.height()

        # -------------------------------------------------
        # Default State
        # -------------------------------------------------

        self.locked = True

        self.opacity = 0.30

        self.visible = True

    # =====================================================
    # Helpers
    # =====================================================

    @property
    def size(self):

        return self.width, self.height

    @property
    def exists(self):

        return Path(self.filename).exists()

    @property
    def is_valid(self):

        return not self.pixmap.isNull()

    def reload(self):

        self.pixmap = QPixmap(self.filename)

        self.width = self.pixmap.width()

        self.height = self.pixmap.height()
