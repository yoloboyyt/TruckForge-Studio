from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QImage, QPainter, QPen, QPixmap

from editor.managers.historymanager import PixelCommand
from editor.tools.tool import Tool


@dataclass(frozen=True, slots=True)
class StrokeSample:
    point: QPointF
    pressure: float = 1.0


class StrokeTool(Tool):
    """One pressure-ready, realtime and atomic raster stroke pipeline."""

    cursor = Qt.CursorShape.BlankCursor
    erase = False
    description = "Pixelstreek"

    def __init__(self, context):
        super().__init__(context)
        self.painting = False
        self.layer = None
        self.canvas = None
        self.before = None
        self.image = None
        self.last_sample = None
        self.secondary = False

    def mouse_press(self, event, canvas):
        if event.button() not in (Qt.MouseButton.LeftButton, Qt.MouseButton.RightButton):
            return
        layer = canvas.layer_at(event.position().toPoint())
        if layer is None or layer.locked or not hasattr(layer, "pixmap"):
            return
        canvas.select_item(layer)
        self.layer = layer
        self.canvas = canvas
        self.before = QPixmap(layer.pixmap)
        self.image = layer.pixmap.toImage().convertToFormat(QImage.Format.Format_ARGB32)
        self.secondary = event.button() == Qt.MouseButton.RightButton
        self.last_sample = self._sample(event, canvas)
        self.painting = True
        self._draw_segment(self.last_sample, self.last_sample)

    def mouse_move(self, event, canvas):
        if not self.painting or self.layer is None:
            return
        sample = self._sample(event, canvas)
        self._draw_segment(self.last_sample, sample)
        self.last_sample = sample

    def mouse_release(self, event, canvas):
        self._finish(commit=True)

    def hover_move(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint())
        if layer is None or not hasattr(layer, "pixmap"):
            canvas.hide_brush_preview()
            canvas.viewport.viewport().setCursor(Qt.CursorShape.CrossCursor)
            return
        canvas.viewport.viewport().setCursor(self.cursor)
        scene = canvas.viewport.mapToScene(event.position().toPoint())
        local = layer.graphics_item.mapFromScene(scene)
        canvas.show_brush_preview(layer, local, self.context.brush_size, self.erase)

    def hover_leave(self, canvas):
        canvas.hide_brush_preview()

    def key_press(self, event, canvas):
        if event.key() != Qt.Key.Key_Escape or not self.painting:
            return False
        self._finish(commit=False)
        canvas.hide_brush_preview()
        return True

    def deactivate(self):
        canvas = self.canvas
        self._finish(commit=True)
        if canvas is not None:
            canvas.hide_brush_preview()
        super().deactivate()

    def _sample(self, event, canvas):
        scene = canvas.viewport.mapToScene(event.position().toPoint())
        point = self.layer.graphics_item.mapFromScene(scene)
        pressure = 1.0
        pressure_getter = getattr(event, "pressure", None)
        if callable(pressure_getter) and getattr(self.context, "brush_pressure_enabled", True):
            pressure = max(0.05, min(1.0, float(pressure_getter())))
        return StrokeSample(point, pressure)

    def _draw_segment(self, start, end):
        painter = QPainter(self.image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        if self.erase:
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            color = Qt.GlobalColor.transparent
        else:
            color = self.context.secondary_color if self.secondary else self.context.primary_color
        width = max(1.0, float(self.context.brush_size) * end.pressure)
        painter.setPen(QPen(
            color, width, Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin,
        ))
        if start.point == end.point:
            painter.drawPoint(end.point)
        else:
            painter.drawLine(start.point, end.point)
        painter.end()
        self.layer.pixmap = QPixmap.fromImage(self.image)
        self.layer.graphics_item.setPixmap(self.layer.pixmap)
        self.canvas.show_brush_preview(
            self.layer, end.point, width, self.erase
        )

    def _finish(self, *, commit):
        if not self.painting or self.layer is None:
            return
        layer, canvas, before = self.layer, self.canvas, self.before
        if commit:
            after = QPixmap.fromImage(self.image)
            layer.pixmap = after
            if before is not None and before.toImage() != after.toImage():
                self.context.history.push(PixelCommand(
                    layer, before, after, self.description
                ))
        elif before is not None:
            layer.pixmap = QPixmap(before)
            layer.graphics_item.setPixmap(layer.pixmap)
        if canvas is not None:
            canvas.layerChanged.emit(layer)
        self.painting = False
        self.layer = None
        self.canvas = None
        self.before = None
        self.image = None
        self.last_sample = None
