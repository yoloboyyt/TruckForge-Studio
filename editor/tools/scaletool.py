from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QTransform

from editor.core.handles import HandleType, ResizeHandle
from editor.tools.tool import Tool
from editor.managers.historymanager import TransformCommand, TransformState


class ScaleTool(Tool):
    """Paint.NET-style directional resizing using eight handles."""

    LEFT = {HandleType.LEFT, HandleType.TOP_LEFT, HandleType.BOTTOM_LEFT}
    RIGHT = {HandleType.RIGHT, HandleType.TOP_RIGHT, HandleType.BOTTOM_RIGHT}
    TOP = {HandleType.TOP, HandleType.TOP_LEFT, HandleType.TOP_RIGHT}
    BOTTOM = {HandleType.BOTTOM, HandleType.BOTTOM_LEFT, HandleType.BOTTOM_RIGHT}
    CORNERS = {
        HandleType.TOP_LEFT, HandleType.TOP_RIGHT,
        HandleType.BOTTOM_LEFT, HandleType.BOTTOM_RIGHT,
    }

    def __init__(self, context):
        super().__init__(context)
        self.dragging = False
        self.layer = None
        self.handle_type = None
        self.start_mouse = QPointF()
        self.start_position = QPointF()
        self.start_scale_x = 1.0
        self.start_scale_y = 1.0
        self.keep_aspect = False
        self.before = None

    def mouse_press(self, event, canvas):
        mouse = canvas.viewport.mapToScene(event.position().toPoint())
        handle = canvas.handles.handle_at(mouse, ResizeHandle)
        layer = self.context.selection.current
        if handle is None or layer is None or layer.locked:
            return
        self.layer = layer
        self.handle_type = handle.handle_type
        self.start_mouse = QPointF(mouse)
        self.start_position = QPointF(layer.position)
        self.start_scale_x = layer.scale_x
        self.start_scale_y = layer.scale_y
        self.keep_aspect = bool(
            event.modifiers() & Qt.KeyboardModifier.ShiftModifier
        )
        self.before = TransformState.capture(layer)
        self.dragging = True

    def mouse_move(self, event, canvas):
        if not self.dragging or self.layer is None:
            return
        mouse = canvas.viewport.mapToScene(event.position().toPoint())
        dx = mouse.x() - self.start_mouse.x()
        dy = mouse.y() - self.start_mouse.y()
        width = max(float(getattr(self.layer, "width", 1)), 1.0)
        height = max(float(getattr(self.layer, "height", 1)), 1.0)
        effective_width = width * self.start_scale_x
        effective_height = height * self.start_scale_y
        new_width, new_height = effective_width, effective_height

        if self.handle_type in self.LEFT:
            new_width -= dx
        elif self.handle_type in self.RIGHT:
            new_width += dx
        if self.handle_type in self.TOP:
            new_height -= dy
        elif self.handle_type in self.BOTTOM:
            new_height += dy

        new_width = max(5.0, new_width)
        new_height = max(5.0, new_height)

        keep_aspect = self.keep_aspect or bool(
            event.modifiers() & Qt.KeyboardModifier.ShiftModifier
        )
        if keep_aspect and self.handle_type in self.CORNERS:
            factor_x = new_width / effective_width
            factor_y = new_height / effective_height
            factor = factor_x if abs(factor_x - 1) >= abs(factor_y - 1) else factor_y
            new_width = max(5.0, effective_width * factor)
            new_height = max(5.0, effective_height * factor)

        position = QPointF(self.start_position)
        if self.handle_type in self.LEFT:
            position.setX(self.start_position.x() + effective_width - new_width)
        if self.handle_type in self.TOP:
            position.setY(self.start_position.y() + effective_height - new_height)

        self.layer.position = position
        self.layer.scale_x = new_width / width
        self.layer.scale_y = new_height / height
        item = self.layer.graphics_item
        item.setPos(position)
        item.setTransform(QTransform.fromScale(self.layer.scale_x, self.layer.scale_y))
        canvas.update_handles()

    def mouse_release(self, event, canvas):
        if self.layer is not None and self.before is not None:
            after = TransformState.capture(self.layer)
            if after != self.before:
                self.context.history.push(TransformCommand(self.layer, self.before, after, "Schaal laag"))
        self.dragging = False
        self.layer = None
        self.handle_type = None
        self.keep_aspect = False
        self.before = None
        canvas.update_handles()
