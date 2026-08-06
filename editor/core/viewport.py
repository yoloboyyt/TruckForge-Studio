"""
========================================================
ETS2 AI Skin Studio V3

Viewport

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QPoint, QRectF, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QPainter,
)
from PySide6.QtWidgets import (
    QGraphicsView,
)
from app.developer_diagnostics import DeveloperDiagnosticsService


class Viewport(QGraphicsView):

    zoomChanged = Signal(float)
    cursorPositionChanged = Signal(object)

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, scene):

        super().__init__(scene)

        self.current_zoom = 1.0

        self.min_zoom = 0.10

        self.max_zoom = 20.0

        self.zoom_factor = 1.15
        self._panning = False
        self._pan_start = QPoint()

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

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)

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
        self.zoomChanged.emit(self.current_zoom)

    def zoom_out(self):

        if self.current_zoom <= self.min_zoom:
            return

        factor = 1 / self.zoom_factor

        self.scale(
            factor,
            factor,
        )

        self.current_zoom *= factor
        self.zoomChanged.emit(self.current_zoom)

    def reset_zoom(self):

        self.resetTransform()

        self.current_zoom = 1.0
        self.zoomChanged.emit(self.current_zoom)

    def fit_canvas(self, rect: QRectF, margin: float = 48.0):
        if rect.isEmpty():
            return
        padded = rect.adjusted(-margin, -margin, margin, margin)
        self.fitInView(padded, Qt.AspectRatioMode.KeepAspectRatio)
        self.centerOn(rect.center())
        self.current_zoom = self.transform().m11()
        self.zoomChanged.emit(self.current_zoom)
        DeveloperDiagnosticsService.log("CANVAS", "Canvas Resize", width=rect.width(), height=rect.height())

    def drawBackground(self, painter, rect):
        scene = self.scene()
        painter.fillRect(rect, scene.settings.workspace_color)
        canvas = rect.intersected(scene.canvas_rect)
        if not canvas.isEmpty():
            painter.fillRect(canvas, scene.checker_brush)

    # =====================================================
    # Events
    # =====================================================

    def wheelEvent(self, event):
        DeveloperDiagnosticsService.log("CANVAS", "Zoom", source="wheel", delta=event.angleDelta().y())
        if event.angleDelta().y() > 0:

            self.zoom_in()

        else:

            self.zoom_out()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton:
            DeveloperDiagnosticsService.log("CANVAS", "Pan", state="started")
            self._panning = True
            self._pan_start = event.position().toPoint()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        self.cursorPositionChanged.emit(
            self.mapToScene(event.position().toPoint())
        )
        if self._panning:
            delta = event.position().toPoint() - self._pan_start
            self._pan_start = event.position().toPoint()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - delta.y())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.MiddleButton and self._panning:
            DeveloperDiagnosticsService.log("CANVAS", "Pan", state="stopped")
            self._panning = False
            self.unsetCursor()
            event.accept()
            return
        super().mouseReleaseEvent(event)
