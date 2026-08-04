from collections import deque

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from editor.tools.tool import Tool


class FillTool(Tool):
    """Contiguous exact-color flood fill."""

    def mouse_press(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint())
        if layer is None or layer.locked or not hasattr(layer, "pixmap"):
            return
        canvas.select_item(layer)
        scene = canvas.viewport.mapToScene(event.position().toPoint())
        local = layer.graphics_item.mapFromScene(scene)
        x, y = int(local.x()), int(local.y())
        image = layer.pixmap.toImage()
        if not (0 <= x < image.width() and 0 <= y < image.height()):
            return
        replacement = self.context.secondary_color if event.button() == Qt.MouseButton.RightButton else self.context.primary_color
        target = image.pixelColor(x, y)
        if target == replacement:
            return
        queue = deque([(x, y)])
        seen = set()
        while queue:
            px, py = queue.popleft()
            if (px, py) in seen or not (0 <= px < image.width() and 0 <= py < image.height()):
                continue
            seen.add((px, py))
            if image.pixelColor(px, py) != target:
                continue
            image.setPixelColor(px, py, replacement)
            queue.extend(((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)))
        layer.pixmap = QPixmap.fromImage(image)
        layer.graphics_item.setPixmap(layer.pixmap)
        canvas.layerChanged.emit(layer)
