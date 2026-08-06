from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4

from PySide6.QtCore import QPointF

from editor.layers.types import LayerType
from app.developer_diagnostics import DeveloperDiagnosticsService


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

    blend_mode: str = "normal"

    # =====================================================
    # Transform
    # =====================================================

    position: QPointF = field(default_factory=QPointF)

    rotation: float = 0.0

    scale_x: float = 1.0

    scale_y: float = 1.0

    z_index: int = 0

    parent_group_id: str | None = None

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
        DeveloperDiagnosticsService.log("LAYERS", "Layer zichtbaar", layer=self.name)

        if self.graphics_item:

            self.graphics_item.setVisible(True)

    def hide(self):

        self.visible = False
        DeveloperDiagnosticsService.log("LAYERS", "Layer verborgen", layer=self.name)

        if self.graphics_item:

            self.graphics_item.setVisible(False)

    def lock(self):

        self.locked = True
        DeveloperDiagnosticsService.log("LAYERS", "Layer vergrendeld", layer=self.name)

    def unlock(self):

        self.locked = False
        DeveloperDiagnosticsService.log("LAYERS", "Layer ontgrendeld", layer=self.name)

    def select(self):

        self.selected = True

    def deselect(self):

        self.selected = False

    def move_to(self, pos: QPointF):
        from editor.managers.transformmanager import TransformState, apply_transform_state

        DeveloperDiagnosticsService.log("LAYERS", "Layer verplaatst", layer=self.name, x=pos.x(), y=pos.y())
        apply_transform_state(
            self,
            TransformState(QPointF(pos), self.rotation, self.scale_x, self.scale_y),
        )

    def rotate_to(self, angle: float):
        from editor.managers.transformmanager import TransformState, apply_transform_state

        DeveloperDiagnosticsService.log("LAYERS", "Layer geroteerd", layer=self.name, angle=angle)
        apply_transform_state(
            self,
            TransformState(QPointF(self.position), angle, self.scale_x, self.scale_y),
        )

    def set_opacity(self, value: float):

        value = max(0.0, min(1.0, value))

        self.opacity = value

        if self.graphics_item:

            self.graphics_item.setOpacity(value)
