from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum

from PySide6.QtCore import QPointF
from PySide6.QtGui import QTransform
from shiboken6 import isValid


class TransformMode(Enum):
    NONE = "none"
    MOVE = "move"
    SCALE = "scale"
    ROTATE = "rotate"


@dataclass(frozen=True, slots=True)
class TransformState:
    position: QPointF
    rotation: float
    scale_x: float
    scale_y: float

    @classmethod
    def capture(cls, layer):
        return cls(
            QPointF(layer.position), layer.rotation, layer.scale_x, layer.scale_y
        )


def apply_transform_state(layer, state: TransformState):
    """The single model-to-QGraphics transform synchronization point."""
    layer.position = QPointF(state.position)
    layer.rotation = state.rotation
    layer.scale_x = state.scale_x
    layer.scale_y = state.scale_y
    item = layer.graphics_item
    if item is not None and isValid(item) and item.scene() is not None:
        item.setTransformOriginPoint(item.boundingRect().center())
        item.setPos(state.position)
        item.setRotation(state.rotation)
        item.setTransform(QTransform.fromScale(state.scale_x, state.scale_y))


class TransformCommand:
    def __init__(self, changes_or_layer, before=None, after=None, description="Transformeer lagen"):
        if isinstance(changes_or_layer, tuple):
            self.changes = changes_or_layer
            # Batch callers historically pass the description as argument 2.
            self.description = before if isinstance(before, str) else description
        else:
            self.changes = ((changes_or_layer, before, after),)
            self.description = description

    @classmethod
    def single(cls, layer, before, after, description="Transformeer laag"):
        return cls(((layer, before, after),), description)

    def undo(self):
        for layer, before, _after in self.changes:
            apply_transform_state(layer, before)

    def redo(self):
        for layer, _before, after in self.changes:
            apply_transform_state(layer, after)


class TransformManager:
    """Atomic transform transactions for one or many selected layers."""

    def __init__(self, history):
        self.history = history
        self.reset()

    def reset(self):
        self.mode = TransformMode.NONE
        self.active = False
        self.layers = ()
        self.before = ()
        self.anchor = QPointF()

    def begin(self, mode: TransformMode, layers, anchor=QPointF()):
        editable = tuple(layer for layer in layers if not layer.locked)
        if not editable:
            self.reset()
            return False
        self.mode = mode
        self.layers = editable
        self.before = tuple((layer, TransformState.capture(layer)) for layer in editable)
        self.anchor = QPointF(anchor)
        self.active = True
        return True

    def move(self, delta: QPointF):
        self._require(TransformMode.MOVE)
        for layer, state in self.before:
            apply_transform_state(
                layer,
                TransformState(
                    state.position + delta, state.rotation,
                    state.scale_x, state.scale_y,
                ),
            )

    def scale(self, factor_x: float, factor_y: float):
        self._require(TransformMode.SCALE)
        for layer, state in self.before:
            local_center = self._local_center(layer)
            center = state.position + local_center
            offset = center - self.anchor
            scaled_center = self.anchor + QPointF(
                offset.x() * factor_x, offset.y() * factor_y
            )
            position = scaled_center - local_center
            apply_transform_state(
                layer,
                TransformState(
                    position, state.rotation,
                    state.scale_x * factor_x, state.scale_y * factor_y,
                ),
            )

    def rotate(self, angle_delta: float):
        self._require(TransformMode.ROTATE)
        radians = math.radians(angle_delta)
        cosine, sine = math.cos(radians), math.sin(radians)
        for layer, state in self.before:
            local_center = self._local_center(layer)
            center = state.position + local_center
            offset = center - self.anchor
            rotated = QPointF(
                offset.x() * cosine - offset.y() * sine,
                offset.x() * sine + offset.y() * cosine,
            )
            apply_transform_state(
                layer,
                TransformState(
                    self.anchor + rotated - local_center,
                    (state.rotation + angle_delta) % 360,
                    state.scale_x,
                    state.scale_y,
                ),
            )

    @staticmethod
    def _local_center(layer):
        item = layer.graphics_item
        if item is not None and isValid(item):
            return item.boundingRect().center()
        pixmap = getattr(layer, "pixmap", None)
        if pixmap is not None and not pixmap.isNull():
            return QPointF(pixmap.width() / 2, pixmap.height() / 2)
        return QPointF()

    def flip_horizontal(self, layers, anchor):
        if self.begin(TransformMode.SCALE, layers, anchor):
            self.scale(-1.0, 1.0)
            self.commit("Spiegel lagen horizontaal")

    def flip_vertical(self, layers, anchor):
        if self.begin(TransformMode.SCALE, layers, anchor):
            self.scale(1.0, -1.0)
            self.commit("Spiegel lagen verticaal")

    def commit(self, description):
        if not self.active:
            return None
        changes = tuple(
            (layer, before, TransformState.capture(layer))
            for layer, before in self.before
            if TransformState.capture(layer) != before
        )
        self.reset()
        if not changes:
            return None
        command = TransformCommand(changes, description)
        self.history.push(command)
        return command

    def cancel(self):
        if self.active:
            for layer, state in self.before:
                apply_transform_state(layer, state)
        self.reset()

    def _require(self, mode):
        if not self.active or self.mode is not mode:
            raise RuntimeError(f"Geen actieve {mode.value}-transactie")

    def is_active(self):
        return self.active
