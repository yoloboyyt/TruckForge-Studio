from __future__ import annotations

from datetime import datetime, timezone

from PySide6.QtGui import QImage, QPixmap

from editor.layers.layer import Layer
from editor.layers.types import LayerType


class AILayer(Layer):
    def __init__(self, image: QImage, generation_metadata: dict):
        super().__init__()
        self.type = LayerType.AI
        self.name = "AI generatie"
        self.pixmap = QPixmap.fromImage(image)
        self.width = self.pixmap.width()
        self.height = self.pixmap.height()
        self.metadata.update(generation_metadata)
        self.metadata.setdefault("created", datetime.now(timezone.utc).isoformat())

    @property
    def is_valid(self):
        return not self.pixmap.isNull()
