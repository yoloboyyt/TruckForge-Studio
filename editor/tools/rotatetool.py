import math

from PySide6.QtCore import QPointF, Qt

from editor.core.handles import RotateHandle
from editor.managers.transformmanager import TransformMode
from editor.tools.tool import Tool


class RotateTool(Tool):
    cursor = Qt.CursorShape.CrossCursor

    def __init__(self, context):
        super().__init__(context)
        self.dragging = False
        self.center = QPointF()
        self.start_angle = 0.0

    @staticmethod
    def _angle(point, center):
        return math.degrees(math.atan2(point.y() - center.y(), point.x() - center.x()))

    def mouse_press(self, event, canvas):
        mouse = canvas.viewport.mapToScene(event.position().toPoint())
        rect = canvas.selection_bounds()
        if canvas.handles.handle_at(mouse, RotateHandle) is None or rect is None:
            return
        self.center = rect.center()
        self.start_angle = self._angle(mouse, self.center)
        self.dragging = self.context.transform.begin(
            TransformMode.ROTATE, self.context.selection.editable, self.center
        )
        if self.dragging:
            canvas.viewport.viewport().setCursor(self.cursor)

    def mouse_move(self, event, canvas):
        if not self.dragging:
            return
        mouse = canvas.viewport.mapToScene(event.position().toPoint())
        delta = self._angle(mouse, self.center) - self.start_angle
        if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            delta = round(delta / 15) * 15
        self.context.transform.rotate(delta)
        canvas.update_handle_geometry()
        canvas.viewport.viewport().update()

    def mouse_release(self, event, canvas):
        if self.dragging:
            self.context.transform.commit("Draai lagen")
        self.dragging = False
        self._restore_cursor(canvas)
        canvas.update_handles()

    def key_press(self, event, canvas):
        if not self.dragging:
            return False
        if event.key() == Qt.Key.Key_Escape:
            self.context.transform.cancel()
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.context.transform.commit("Draai lagen")
        else:
            return False
        self.dragging = False
        self._restore_cursor(canvas)
        canvas.update_handles()
        canvas.viewport.viewport().update()
        return True

    @staticmethod
    def _restore_cursor(canvas):
        current = getattr(getattr(canvas, "context", None), "tools", None)
        cursor = current.current.cursor if current and current.current else Qt.CursorShape.ArrowCursor
        canvas.viewport.viewport().setCursor(cursor)

    def deactivate(self):
        self.dragging = False
        super().deactivate()
