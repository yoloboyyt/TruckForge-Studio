from PySide6.QtCore import Qt

from editor.tools.tool import Tool


class SelectionTool(Tool):
    """Select the topmost editable layer under the pointer."""

    def mouse_press(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint())
        if layer is None:
            if not event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                canvas.clear_selection()
        else:
            canvas.select_item(layer, append=bool(event.modifiers() & Qt.KeyboardModifier.ControlModifier))
