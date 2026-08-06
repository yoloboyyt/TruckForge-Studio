from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor

from editor.tools.tool import Tool


class ColorPickerTool(Tool):
    colorPicked = Signal(QColor, bool)
    cursor = Qt.CursorShape.CrossCursor

    def mouse_press(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint(), include_locked=True)
        if layer is None or not hasattr(layer, "pixmap"):
            return
        scene = canvas.viewport.mapToScene(event.position().toPoint())
        local = layer.graphics_item.mapFromScene(scene)
        x, y = int(local.x()), int(local.y())
        image = layer.pixmap.toImage()
        if not (0 <= x < image.width() and 0 <= y < image.height()):
            return
        color = image.pixelColor(x, y)
        secondary = event.button() == Qt.MouseButton.RightButton
        if secondary:
            self.context.secondary_color = QColor(color)
        else:
            self.context.primary_color = QColor(color)
        self.colorPicked.emit(color, secondary)
