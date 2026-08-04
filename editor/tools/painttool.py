from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainter, QPen, QPixmap

from editor.tools.tool import Tool


class PaintTool(Tool):
    def __init__(self, context):
        super().__init__(context)
        self.painting = False
        self.layer = None
        self.last_point = QPointF()

    def _point(self, event, canvas):
        scene = canvas.viewport.mapToScene(event.position().toPoint())
        return self.layer.graphics_item.mapFromScene(scene)

    def mouse_press(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint())
        if layer is None or layer.locked or not hasattr(layer, "pixmap"):
            return
        canvas.select_item(layer)
        self.layer = layer
        self.last_point = self._point(event, canvas)
        self.painting = True
        self._draw(self.last_point, self.last_point, event.button() == Qt.MouseButton.RightButton)

    def mouse_move(self, event, canvas):
        if not self.painting or self.layer is None:
            return
        point = self._point(event, canvas)
        self._draw(self.last_point, point, bool(event.buttons() & Qt.MouseButton.RightButton))
        self.last_point = point

    def mouse_release(self, event, canvas):
        if self.layer is not None:
            canvas.layerChanged.emit(self.layer)
        self.painting = False
        self.layer = None

    def _draw(self, start, end, secondary=False):
        image = self.layer.pixmap.toImage()
        painter = QPainter(image)
        color = self.context.secondary_color if secondary else self.context.primary_color
        pen = QPen(color, self.context.brush_size, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.drawLine(start, end)
        painter.end()
        self.layer.pixmap = QPixmap.fromImage(image)
        self.layer.graphics_item.setPixmap(self.layer.pixmap)
