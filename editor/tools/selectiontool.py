from editor.tools.tool import Tool


class SelectionTool(Tool):
    """Select the topmost editable layer under the pointer."""

    def mouse_press(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint())
        if layer is None:
            canvas.clear_selection()
        else:
            canvas.select_item(layer)

