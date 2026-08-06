from PySide6.QtCore import QPointF, Qt

from editor.managers.transformmanager import TransformMode
from editor.tools.tool import Tool


class MoveTool(Tool):
    cursor = Qt.CursorShape.SizeAllCursor

    def __init__(self, context):
        super().__init__(context)
        self.dragging = False
        self.start_mouse = QPointF()
        self.snap_origin = QPointF()

    def mouse_press(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint())
        modifiers = event.modifiers()
        if layer is not None and not self.context.selection.is_selected(layer):
            append = bool(modifiers & (
                Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier
            ))
            canvas.select_item(layer, append=append)
        if layer is None:
            if not modifiers & (
                Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier
            ):
                canvas.clear_selection()
            return
        if layer.locked:
            return
        layers = self.context.selection.editable
        if not layers:
            return
        self.start_mouse = canvas.viewport.mapToScene(event.position().toPoint())
        self.snap_origin = QPointF(self.context.selection.current.position)
        self.dragging = self.context.transform.begin(TransformMode.MOVE, layers)
        if self.dragging:
            canvas.viewport.viewport().setCursor(Qt.CursorShape.ClosedHandCursor)

    def mouse_move(self, event, canvas):
        if not self.dragging:
            return
        current = canvas.viewport.mapToScene(event.position().toPoint())
        delta = current - self.start_mouse
        if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            if abs(delta.x()) >= abs(delta.y()):
                delta.setY(0)
            else:
                delta.setX(0)
        delta = canvas.snap_move_delta(self.snap_origin, delta)
        self.context.transform.move(delta)
        canvas.update_handle_geometry()
        canvas.viewport.viewport().update()

    def mouse_release(self, event, canvas):
        if self.dragging:
            self.context.transform.commit("Verplaats lagen")
        self.dragging = False
        canvas.viewport.viewport().setCursor(self.cursor)
        canvas.update_handles()

    def key_press(self, event, canvas):
        if event.key() != Qt.Key.Key_Escape or not self.dragging:
            return False
        self.context.transform.cancel()
        self.dragging = False
        canvas.viewport.viewport().setCursor(self.cursor)
        canvas.update_handles()
        canvas.viewport.viewport().update()
        return True

    def deactivate(self):
        self.dragging = False
        super().deactivate()
