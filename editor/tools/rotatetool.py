import math

from PySide6.QtCore import QPointF, Qt

from editor.tools.tool import Tool
from editor.core.handles import RotateHandle


class RotateTool(Tool):
    """Rotate a layer around its visual centre by dragging."""

    def __init__(self, context):
        super().__init__(context)
        self.dragging = False
        self.layer = None
        self.center = QPointF()
        self.start_angle = 0.0
        self.start_rotation = 0.0

    @staticmethod
    def _angle(point, center):
        return math.degrees(math.atan2(point.y() - center.y(), point.x() - center.x()))

    def mouse_press(self, event, canvas):
        mouse = canvas.viewport.mapToScene(event.position().toPoint())
        handle = canvas.handles.handle_at(mouse, RotateHandle)
        if handle is None:
            return
        layer = self.context.selection.current
        if layer is None or layer.locked:
            return
        canvas.select_item(layer)
        item = layer.graphics_item
        if item is None:
            return
        self.layer = layer
        self.center = item.sceneBoundingRect().center()
        self.start_angle = self._angle(mouse, self.center)
        self.start_rotation = layer.rotation
        self.dragging = True

    def mouse_move(self, event, canvas):
        if not self.dragging or self.layer is None:
            return
        mouse = canvas.viewport.mapToScene(event.position().toPoint())
        rotation = self.start_rotation + self._angle(mouse, self.center) - self.start_angle
        if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            rotation = round(rotation / 15) * 15
        self.layer.rotate_to(rotation % 360)
        canvas.update_handles()

    def mouse_release(self, event, canvas):
        self.dragging = False
        self.layer = None
        canvas.update_handles()
