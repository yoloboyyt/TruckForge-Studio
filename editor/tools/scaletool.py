from PySide6.QtCore import QPointF, Qt

from editor.core.handles import HandleType, ResizeHandle
from editor.managers.transformmanager import TransformMode
from editor.tools.tool import Tool


class ScaleTool(Tool):
    cursor = Qt.CursorShape.SizeAllCursor
    LEFT = {HandleType.LEFT, HandleType.TOP_LEFT, HandleType.BOTTOM_LEFT}
    RIGHT = {HandleType.RIGHT, HandleType.TOP_RIGHT, HandleType.BOTTOM_RIGHT}
    TOP = {HandleType.TOP, HandleType.TOP_LEFT, HandleType.TOP_RIGHT}
    BOTTOM = {HandleType.BOTTOM, HandleType.BOTTOM_LEFT, HandleType.BOTTOM_RIGHT}
    CORNERS = {HandleType.TOP_LEFT, HandleType.TOP_RIGHT,
               HandleType.BOTTOM_LEFT, HandleType.BOTTOM_RIGHT}

    def __init__(self, context):
        super().__init__(context)
        self.dragging = False
        self.handle_type = None
        self.start_mouse = QPointF()
        self.start_rect = None

    def mouse_press(self, event, canvas):
        mouse = canvas.viewport.mapToScene(event.position().toPoint())
        handle = canvas.handles.handle_at(mouse, ResizeHandle)
        rect = canvas.selection_bounds()
        if handle is None or rect is None:
            return
        self.handle_type = handle.handle_type
        self.start_mouse = QPointF(mouse)
        self.start_rect = rect
        anchor = QPointF(
            rect.right() if self.handle_type in self.LEFT else rect.left()
            if self.handle_type in self.RIGHT else rect.center().x(),
            rect.bottom() if self.handle_type in self.TOP else rect.top()
            if self.handle_type in self.BOTTOM else rect.center().y(),
        )
        self.dragging = self.context.transform.begin(
            TransformMode.SCALE, self.context.selection.editable, anchor
        )
        if self.dragging:
            canvas.viewport.viewport().setCursor(handle.cursor())

    def mouse_move(self, event, canvas):
        if not self.dragging:
            return
        mouse = canvas.viewport.mapToScene(event.position().toPoint())
        delta = mouse - self.start_mouse
        width, height = self.start_rect.width(), self.start_rect.height()
        new_width, new_height = width, height
        if self.handle_type in self.LEFT:
            new_width -= delta.x()
        elif self.handle_type in self.RIGHT:
            new_width += delta.x()
        if self.handle_type in self.TOP:
            new_height -= delta.y()
        elif self.handle_type in self.BOTTOM:
            new_height += delta.y()
        factor_x = max(new_width, 5.0) / max(width, 1.0)
        factor_y = max(new_height, 5.0) / max(height, 1.0)
        if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier
                and self.handle_type in self.CORNERS):
            factor = factor_x if abs(factor_x - 1) >= abs(factor_y - 1) else factor_y
            factor_x = factor_y = factor
        self.context.transform.scale(factor_x, factor_y)
        canvas.update_handle_geometry()
        canvas.viewport.viewport().update()

    def mouse_release(self, event, canvas):
        if self.dragging:
            self.context.transform.commit("Schaal lagen")
        self.dragging = False
        self.handle_type = None
        self.start_rect = None
        self._restore_cursor(canvas)
        canvas.update_handles()

    def key_press(self, event, canvas):
        if not self.dragging:
            return False
        if event.key() == Qt.Key.Key_Escape:
            self.context.transform.cancel()
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.context.transform.commit("Schaal lagen")
        else:
            return False
        self.dragging = False
        self.handle_type = None
        self.start_rect = None
        self._restore_cursor(canvas)
        canvas.update_handles()
        canvas.viewport.viewport().update()
        return True

    def _restore_cursor(self, canvas):
        current = getattr(getattr(canvas, "context", None), "tools", None)
        cursor = current.current.cursor if current and current.current else Qt.CursorShape.ArrowCursor
        canvas.viewport.viewport().setCursor(cursor)

    def deactivate(self):
        self.dragging = False
        super().deactivate()
