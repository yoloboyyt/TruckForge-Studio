from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPen
from PySide6.QtWidgets import QGraphicsLineItem, QGraphicsRectItem
from shiboken6 import isValid

from editor.core.handles import HandleType, ResizeHandle, RotateHandle
from app.developer_diagnostics import DeveloperDiagnosticsService


class HandleManager:
    """Draws eight resize handles and one rotation handle for a layer."""

    ROTATE_OFFSET = 35

    def __init__(self, scene):
        self.scene = scene
        self.handles = []
        self.connector = None
        self.outline = None

    def clear(self):
        if self.handles or self.connector is not None or self.outline is not None:
            DeveloperDiagnosticsService.log("HANDLES", "Handle verborgen", count=len(self.handles))
        for handle in self.handles:
            if isValid(handle) and handle.scene() is self.scene:
                self.scene.removeItem(handle)
                DeveloperDiagnosticsService.log("HANDLES", "Handle verwijderd", handle=type(handle).__name__)
        self.handles.clear()
        if (
            self.connector is not None
            and isValid(self.connector)
            and self.connector.scene() is self.scene
        ):
            self.scene.removeItem(self.connector)
        self.connector = None
        if (
            self.outline is not None
            and isValid(self.outline)
            and self.outline.scene() is self.scene
        ):
            self.scene.removeItem(self.outline)
        self.outline = None

    def show_for(self, layers):
        if layers is None:
            layers = ()
        elif not isinstance(layers, (tuple, list)):
            layers = (layers,)
        DeveloperDiagnosticsService.log("HANDLES", "Handle update", count=len(layers))
        self.clear()
        rect = self._bounds_for(layers)
        if rect is None:
            return

        self.outline = QGraphicsRectItem(rect)
        self.outline.setPen(QPen(QColor("#00A8FF"), 1, Qt.PenStyle.DashLine))
        self.outline.setBrush(Qt.BrushStyle.NoBrush)
        self.outline.setZValue(9998)
        self.scene.addItem(self.outline)
        positions, center_x, top, rotate_y = self._geometry(rect)
        for handle_type, (x, y) in positions.items():
            handle = ResizeHandle(handle_type)
            handle.setPos(x, y)
            self.scene.addItem(handle)
            self.handles.append(handle)
            DeveloperDiagnosticsService.log("HANDLES", "Nieuwe handle", handle=handle_type.name)

        self.connector = QGraphicsLineItem(center_x, top, center_x, rotate_y)
        self.connector.setPen(QPen(QColor("#00A8FF"), 1, Qt.PenStyle.DashLine))
        self.connector.setZValue(9999)
        self.scene.addItem(self.connector)

        rotate = RotateHandle()
        rotate.setPos(center_x, rotate_y)
        self.scene.addItem(rotate)
        self.handles.append(rotate)
        DeveloperDiagnosticsService.log("HANDLES", "Handle zichtbaar", count=len(self.handles))

    def update_for(self, layers):
        """Move existing handle items without reallocating them during a drag."""
        rect = self._bounds_for(layers)
        if rect is None:
            self.clear()
            return
        if (
            self.outline is None or self.connector is None or len(self.handles) != 9
            or not self.is_usable(self.outline) or not self.is_usable(self.connector)
            or any(not self.is_usable(handle) for handle in self.handles)
        ):
            self.show_for(layers)
            return
        self.outline.setRect(rect)
        positions, center_x, top, rotate_y = self._geometry(rect)
        resize_handles = {
            handle.handle_type: handle
            for handle in self.handles
            if isinstance(handle, ResizeHandle)
        }
        for handle_type, position in positions.items():
            resize_handles[handle_type].setPos(*position)
        rotate = next(handle for handle in self.handles if isinstance(handle, RotateHandle))
        rotate.setPos(center_x, rotate_y)
        self.connector.setLine(center_x, top, center_x, rotate_y)

    def _bounds_for(self, layers):
        rect = None
        for layer in layers:
            if not layer.visible or layer.locked:
                continue
            item = layer.graphics_item
            if item is None:
                DeveloperDiagnosticsService.log("WARNINGS", "graphics_item == None", layer=getattr(layer, "name", None))
                continue
            if not isValid(item):
                DeveloperDiagnosticsService.log("WARNINGS", "Ongeldige Python-wrapper", layer=getattr(layer, "name", None))
                layer.graphics_item = None
                continue
            if item.scene() is None:
                DeveloperDiagnosticsService.log("WARNINGS", "graphics_item.scene() == None", layer=getattr(layer, "name", None))
                layer.graphics_item = None
                continue
            if item.scene() is not self.scene:
                DeveloperDiagnosticsService.log("WARNINGS", "Graphics item in andere scene", layer=getattr(layer, "name", None))
                layer.graphics_item = None
                continue
            bounds = item.sceneBoundingRect()
            rect = bounds if rect is None else rect.united(bounds)
        return rect

    def _geometry(self, rect):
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

        rotate_y = top - self.ROTATE_OFFSET
        return positions, center_x, top, rotate_y

    def is_usable(self, item):
        """Return whether an item is alive and owned by this manager's scene."""
        return item is not None and isValid(item) and item.scene() is self.scene

    def handle_at(self, scene_position, handle_class=None):
        for item in self.scene.items(scene_position):
            if item in self.handles and (handle_class is None or isinstance(item, handle_class)):
                return item
        return None
