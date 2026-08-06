import cv2
import numpy as np

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap

from editor.managers.historymanager import PixelCommand
from editor.tools.tool import Tool


class FillTool(Tool):
    """Native contiguous exact-RGBA flood fill suitable for 4K templates."""

    cursor = Qt.CursorShape.CrossCursor

    def mouse_press(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint())
        if layer is None or layer.locked or not hasattr(layer, "pixmap"):
            return
        canvas.select_item(layer)
        scene = canvas.viewport.mapToScene(event.position().toPoint())
        local = layer.graphics_item.mapFromScene(scene)
        x, y = int(local.x()), int(local.y())
        image = layer.pixmap.toImage().convertToFormat(QImage.Format.Format_RGBA8888)
        if not (0 <= x < image.width() and 0 <= y < image.height()):
            return
        replacement = (
            self.context.secondary_color
            if event.button() == Qt.MouseButton.RightButton
            else self.context.primary_color
        )
        target = image.pixelColor(x, y)
        if target == replacement:
            return
        before = QPixmap(layer.pixmap)
        pixels = np.frombuffer(image.bits(), dtype=np.uint8).reshape(
            image.height(), image.bytesPerLine()
        )[:, :image.width() * 4].reshape(image.height(), image.width(), 4)
        rgba = pixels.copy()
        # Encode lossless RGBA equality into three float channels; OpenCV's
        # native flood fill then produces the connected-region mask.
        encoded = np.empty((image.height(), image.width(), 3), dtype=np.float32)
        encoded[:, :, 0] = rgba[:, :, 0]
        encoded[:, :, 1] = rgba[:, :, 1]
        encoded[:, :, 2] = rgba[:, :, 2].astype(np.float32) * 256 + rgba[:, :, 3]
        mask = np.zeros((image.height() + 2, image.width() + 2), dtype=np.uint8)
        cv2.floodFill(
            encoded, mask, (x, y), (0, 0, 0),
            loDiff=(0, 0, 0), upDiff=(0, 0, 0),
            flags=4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8),
        )
        region = mask[1:-1, 1:-1] != 0
        rgba[region] = (
            replacement.red(), replacement.green(), replacement.blue(), replacement.alpha()
        )
        result = QImage(
            rgba.data, image.width(), image.height(), rgba.strides[0],
            QImage.Format.Format_RGBA8888,
        ).copy()
        layer.pixmap = QPixmap.fromImage(result)
        layer.graphics_item.setPixmap(layer.pixmap)
        self.context.history.push(PixelCommand(layer, before, layer.pixmap, "Vul kleurvlak"))
        canvas.layerChanged.emit(layer)
