"""
========================================================
ETS2 AI Skin Studio V3

Scene

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QBrush, QPainter, QPixmap
from PySide6.QtWidgets import QGraphicsScene
from app.developer_diagnostics import DeveloperDiagnosticsService


class Scene(QGraphicsScene):

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, settings, parent=None):

        super().__init__(parent)

        self.settings = settings
        self._canvas_rect = QRectF()
        self._checker_brush = self._make_checker_brush()

        self._scene_size = 10000

        self.initialize()

    # =====================================================
    # Initialize
    # =====================================================

    def initialize(self):

        half = self._scene_size / 2

        self.setSceneRect(
            QRectF(
                -half,
                -half,
                self._scene_size,
                self._scene_size,
            )
        )

        self.setBackgroundBrush(
            QBrush(self.settings.workspace_color)
        )

    # =====================================================
    # Scene
    # =====================================================

    @staticmethod
    def _detach_layer(item):
        layer = item.data(0)
        if layer is not None and getattr(layer, "graphics_item", None) is item:
            layer.graphics_item = None

    def removeItem(self, item):
        # Removing an item does not necessarily destroy its Python wrapper,
        # but it is no longer a usable representation of its layer.
        self._detach_layer(item)
        DeveloperDiagnosticsService.log("CANVAS", "Scene.removeItem()", item_type=type(item).__name__)
        super().removeItem(item)

    def clear(self):
        # super().clear() deletes the C++ items immediately.  Break model
        # references while all wrappers are still valid.
        items = self.items()
        DeveloperDiagnosticsService.log("CANVAS", "Scene.clear()", item_count=len(items))
        for item in items:
            self._detach_layer(item)
        super().clear()

    def addItem(self, item):
        super().addItem(item)
        DeveloperDiagnosticsService.log("CANVAS", "Scene.addItem()", item_type=type(item).__name__)

    def clear_scene(self):

        self.clear()

    def reset(self):

        self.clear_scene()

        self.initialize()

    # =====================================================
    # Background
    # =====================================================

    def set_background(self, color):
        self.settings.workspace_color = QColor(color)
        self.setBackgroundBrush(QBrush(self.settings.workspace_color))

    def set_canvas_rect(self, rect):
        self._canvas_rect = QRectF(rect)
        self.update()

    def _make_checker_brush(self):
        size = max(4, int(self.settings.checker_size))
        tile = QPixmap(size * 2, size * 2)
        tile.fill(self.settings.checker_light)
        painter = QPainter(tile)
        painter.fillRect(size, 0, size, size, self.settings.checker_dark)
        painter.fillRect(0, size, size, size, self.settings.checker_dark)
        painter.end()
        return QBrush(tile)

    # =====================================================
    # Helpers
    # =====================================================

    @property
    def scene_size(self):

        return self._scene_size

    @property
    def canvas_rect(self):
        return QRectF(self._canvas_rect)

    @property
    def checker_brush(self):
        return self._checker_brush

    @property
    def item_count(self):

        return len(self.items())
