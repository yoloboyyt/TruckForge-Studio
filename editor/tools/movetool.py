"""
========================================================
ETS2 AI Skin Studio V3

Move Tool

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QPointF

from editor.tools.tool import Tool


class MoveTool(Tool):

    def __init__(self, context):

        super().__init__(context)

        self.dragging = False

        self.start_mouse = QPointF()

        self.start_position = QPointF()

    # =====================================================
    # Mouse
    # =====================================================

    def mouse_press(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint()) or self.context.selection.current

        if layer is None or layer.locked:
            return

        canvas.select_item(layer)

        self.dragging = True

        self.start_mouse = canvas.viewport.mapToScene(
            event.position().toPoint()
        )

        self.start_position = layer.position

    def mouse_move(self, event, canvas):

        if not self.dragging:
            return

        layer = self.context.selection.current

        if layer is None:
            return

        current = canvas.viewport.mapToScene(
            event.position().toPoint()
        )

        delta = current - self.start_mouse

        layer.move_to(
            self.start_position + delta
        )
        canvas.update_handles()

    def mouse_release(self, event, canvas):

        self.dragging = False
        canvas.update_handles()
