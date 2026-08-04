"""
========================================================
ETS2 AI Skin Studio V3

Viewport

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QColor,
    QPainter,
)
from PySide6.QtWidgets import (
    QGraphicsView,
)


class Viewport(QGraphicsView):

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, scene):

        super().__init__(scene)

        self.current_zoom = 1.0

        self.min_zoom = 0.10

        self.max_zoom = 20.0

        self.zoom_factor = 1.15

        self.initialize()

    # =====================================================
    # Initialize
    # =====================================================

    def initialize(self):

        self.setBackgroundBrush(
            QColor("#202225")
        )

        self.setRenderHint(
            QPainter.Antialiasing,
            True,
        )

        self.setRenderHint(
            QPainter.SmoothPixmapTransform,
            True,
        )

        self.setViewportUpdateMode(
            QGraphicsView.FullViewportUpdate
        )

        self.setTransformationAnchor(
            QGraphicsView.AnchorUnderMouse
        )

        self.setResizeAnchor(
            QGraphicsView.AnchorViewCenter
        )

        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.setDragMode(
            QGraphicsView.NoDrag
        )

    # =====================================================
    # Zoom
    # =====================================================

    def zoom_in(self):

        if self.current_zoom >= self.max_zoom:
            return

        self.scale(
            self.zoom_factor,
            self.zoom_factor,
        )

        self.current_zoom *= self.zoom_factor

    def zoom_out(self):

        if self.current_zoom <= self.min_zoom:
            return

        factor = 1 / self.zoom_factor

        self.scale(
            factor,
            factor,
        )

        self.current_zoom *= factor

    def reset_zoom(self):

        self.resetTransform()

        self.current_zoom = 1.0

    # =====================================================
    # Events
    # =====================================================

    def wheelEvent(self, event):

        if event.angleDelta().y() > 0:

            self.zoom_in()

        else:

            self.zoom_out()
