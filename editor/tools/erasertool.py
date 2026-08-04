from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter, QPen, QPixmap

from editor.tools.tool import Tool


class EraserTool(Tool):
    def __init__(self, context):
        super().__init__(context)
        self.erasing = False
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
        self.erasing = True
        self._erase(self.last_point, self.last_point)

    def mouse_move(self, event, canvas):
        if not self.erasing or self.layer is None:
            return
        point = self._point(event, canvas)
        self._erase(self.last_point, point)
        self.last_point = point

    def mouse_release(self, event, canvas):
        if self.layer is not None:
            canvas.layerChanged.emit(self.layer)
        self.erasing = False
        self.layer = None

    def _erase(self, start, end):
        image = self.layer.pixmap.toImage().convertToFormat(QImage.Format.Format_ARGB32)
        painter = QPainter(image)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
        painter.setPen(QPen(Qt.GlobalColor.transparent, self.context.brush_size, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(start, end)
        painter.end()
        self.layer.pixmap = QPixmap.fromImage(image)
        self.layer.graphics_item.setPixmap(self.layer.pixmap)
