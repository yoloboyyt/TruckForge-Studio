from enum import Enum

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QBrush,
    QPainter,
    QPainterPath,
    QPen,
)

from PySide6.QtWidgets import QGraphicsItem


# =====================================================
# Handle Types
# =====================================================

class HandleType(Enum):

    TOP_LEFT = 0
    TOP = 1
    TOP_RIGHT = 2

    LEFT = 3
    RIGHT = 4

    BOTTOM_LEFT = 5
    BOTTOM = 6
    BOTTOM_RIGHT = 7

    ROTATE = 8


# =====================================================
# Base Handle
# =====================================================

class BaseHandle(QGraphicsItem):

    SIZE = 10
    HIT_SIZE = 24

    def __init__(self, handle_type):

        super().__init__()

        self.handle_type = handle_type

        self.hover = False

        self.setAcceptedMouseButtons(
            Qt.MouseButton.LeftButton
        )

        self.setAcceptHoverEvents(True)

        self.setFlag(
            QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations,
            True
        )

        self.setZValue(100000)

        self.setCursor(
            self.cursor_shape()
        )

    # -------------------------------------------------
    # Geometry
    # -------------------------------------------------

    def boundingRect(self):

        s = self.SIZE / 2

        return QRectF(
            -s,
            -s,
            self.SIZE,
            self.SIZE
        )

    def shape(self):

        s = self.HIT_SIZE / 2

        path = QPainterPath()

        path.addRect(
            QRectF(
                -s,
                -s,
                self.HIT_SIZE,
                self.HIT_SIZE
            )
        )

        return path

    # -------------------------------------------------
    # Hover
    # -------------------------------------------------

    def hoverEnterEvent(self, event):

        self.hover = True

        self.update()

    def hoverLeaveEvent(self, event):

        self.hover = False

        self.update()

    # -------------------------------------------------
    # Cursor
    # -------------------------------------------------

    def cursor_shape(self):

        mapping = {

            HandleType.TOP_LEFT:
                Qt.CursorShape.SizeFDiagCursor,

            HandleType.BOTTOM_RIGHT:
                Qt.CursorShape.SizeFDiagCursor,

            HandleType.TOP_RIGHT:
                Qt.CursorShape.SizeBDiagCursor,

            HandleType.BOTTOM_LEFT:
                Qt.CursorShape.SizeBDiagCursor,

            HandleType.LEFT:
                Qt.CursorShape.SizeHorCursor,

            HandleType.RIGHT:
                Qt.CursorShape.SizeHorCursor,

            HandleType.TOP:
                Qt.CursorShape.SizeVerCursor,

            HandleType.BOTTOM:
                Qt.CursorShape.SizeVerCursor,

            HandleType.ROTATE:
                Qt.CursorShape.CrossCursor,
        }

        return mapping[self.handle_type]
# =====================================================
# Resize Handle
# =====================================================

class ResizeHandle(BaseHandle):

    def paint(self, painter, option, widget):

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        rect = self.boundingRect()

        # Hover glow

        if self.hover:

            painter.setPen(
                Qt.PenStyle.NoPen
            )

            painter.setBrush(
                QColor(0, 120, 255, 70)
            )

            painter.drawEllipse(
                rect.adjusted(
                    -5,
                    -5,
                    5,
                    5
                )
            )

        # Photoshop style

        painter.setPen(
            QPen(
                QColor("#2D8CFF"),
                1.5
            )
        )

        painter.setBrush(
            QBrush(
                QColor("white")
            )
        )

        painter.drawRect(rect)


# =====================================================
# Rotate Handle
# =====================================================

class RotateHandle(BaseHandle):

    SIZE = 14

    HIT_SIZE = 28

    def paint(self, painter, option, widget):

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        rect = self.boundingRect()

        # Hover glow

        if self.hover:

            painter.setPen(
                Qt.PenStyle.NoPen
            )

            painter.setBrush(
                QColor(0, 120, 255, 70)
            )

            painter.drawEllipse(
                rect.adjusted(
                    -6,
                    -6,
                    6,
                    6
                )
            )

        painter.setPen(
            QPen(
                QColor("#2D8CFF"),
                2
            )
        )

        painter.setBrush(
            QBrush(
                QColor("white")
            )
        )

        painter.drawEllipse(rect)

    # -------------------------------------------------
    # Cursor
    # -------------------------------------------------

    def cursor_shape(self):

        return Qt.CursorShape.CrossCursor
