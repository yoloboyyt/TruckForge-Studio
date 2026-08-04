from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4

from PySide6.QtCore import QPointF

from editor.layers.types import LayerType


@dataclass(slots=True)
class Layer:

    # =====================================================
    # Identity
    # =====================================================

    id: str = field(default_factory=lambda: str(uuid4()))

    name: str = "Layer"

    type: LayerType | None = None

    # =====================================================
    # Visibility
    # =====================================================

    visible: bool = True

    locked: bool = False

    selected: bool = False

    opacity: float = 1.0

    # =====================================================
    # Transform
    # =====================================================

    position: QPointF = field(default_factory=QPointF)

    rotation: float = 0.0

    scale_x: float = 1.0

    scale_y: float = 1.0

    z_index: int = 0

    # =====================================================
    # Graphics
    # =====================================================

    graphics_item = None

    thumbnail = None

    metadata: dict = field(default_factory=dict)

    # =====================================================
    # Helpers
    # =====================================================

    @property
    def is_visible(self):

        return self.visible

    @property
    def is_locked(self):

        return self.locked

    def show(self):

        self.visible = True

        if self.graphics_item:

            self.graphics_item.setVisible(True)

    def hide(self):

        self.visible = False

        if self.graphics_item:

            self.graphics_item.setVisible(False)

    def lock(self):

        self.locked = True

    def unlock(self):

        self.locked = False

    def select(self):

        self.selected = True

    def deselect(self):

        self.selected = False

    def move_to(self, pos: QPointF):

        self.position = pos

        if self.graphics_item:

            self.graphics_item.setPos(pos)

    def rotate_to(self, angle: float):

        self.rotation = angle

        if self.graphics_item:

            self.graphics_item.setRotation(angle)

    def set_opacity(self, value: float):

        value = max(0.0, min(1.0, value))

        self.opacity = value

        if self.graphics_item:

            self.graphics_item.setOpacity(value)
