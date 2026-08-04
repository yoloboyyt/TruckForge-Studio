from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPen
from PySide6.QtWidgets import QGraphicsLineItem, QGraphicsRectItem

from editor.core.handles import HandleType, ResizeHandle, RotateHandle


class HandleManager:
    """Draws eight resize handles and one rotation handle for a layer."""

    ROTATE_OFFSET = 35

    def __init__(self, scene):
        self.scene = scene
        self.handles = []
        self.connector = None
        self.outline = None

    def clear(self):
        for handle in self.handles:
            if handle.scene() is self.scene:
                self.scene.removeItem(handle)
        self.handles.clear()
        if self.connector is not None and self.connector.scene() is self.scene:
            self.scene.removeItem(self.connector)
        self.connector = None
        if self.outline is not None and self.outline.scene() is self.scene:
            self.scene.removeItem(self.outline)
        self.outline = None

    def show_for(self, layer):
        self.clear()
        if layer is None or not layer.visible or layer.locked or layer.graphics_item is None:
            return

        rect = layer.graphics_item.sceneBoundingRect()

        self.outline = QGraphicsRectItem(rect)
        self.outline.setPen(QPen(QColor("#00A8FF"), 1, Qt.PenStyle.DashLine))
        self.outline.setBrush(Qt.BrushStyle.NoBrush)
        self.outline.setZValue(9998)
        self.scene.addItem(self.outline)
        left, right = rect.left(), rect.right()
        top, bottom = rect.top(), rect.bottom()
        center_x, center_y = rect.center().x(), rect.center().y()
        positions = {
            HandleType.TOP_LEFT: (left, top),
            HandleType.TOP: (center_x, top),
            HandleType.TOP_RIGHT: (right, top),
            HandleType.RIGHT: (right, center_y),
            HandleType.BOTTOM_RIGHT: (right, bottom),
            HandleType.BOTTOM: (center_x, bottom),
            HandleType.BOTTOM_LEFT: (left, bottom),
            HandleType.LEFT: (left, center_y),
        }

        for handle_type, (x, y) in positions.items():
            handle = ResizeHandle(handle_type)
            handle.setPos(x, y)
            self.scene.addItem(handle)
            self.handles.append(handle)

        rotate_y = top - self.ROTATE_OFFSET
        self.connector = QGraphicsLineItem(center_x, top, center_x, rotate_y)
        self.connector.setPen(QPen(QColor("#00A8FF"), 1, Qt.PenStyle.DashLine))
        self.connector.setZValue(9999)
        self.scene.addItem(self.connector)

        rotate = RotateHandle()
        rotate.setPos(center_x, rotate_y)
        self.scene.addItem(rotate)
        self.handles.append(rotate)

    def handle_at(self, scene_position, handle_class=None):
        for item in self.scene.items(scene_position):
            if item in self.handles and (handle_class is None or isinstance(item, handle_class)):
                return item
        return None
