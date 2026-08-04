"""
========================================================
ETS2 AI Skin Studio V3

Handles

Version : 3.0.0
========================================================
"""

from enum import Enum

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QBrush,
    QPen,
)

from PySide6.QtWidgets import (
    QGraphicsRectItem,
    QGraphicsEllipseItem,
)


class HandleType(Enum):

    TOP_LEFT = 0

    TOP = 1

    TOP_RIGHT = 2

    RIGHT = 3

    BOTTOM_RIGHT = 4

    BOTTOM = 5

    BOTTOM_LEFT = 6

    LEFT = 7

    ROTATE = 8


class Handle(QGraphicsRectItem):

    SIZE = 10

    def __init__(

        self,

        handle_type,

        parent=None,

    ):

        super().__init__(parent)

        self.handle_type = handle_type

        self.initialize()

    # =====================================================
    # Initialize
    # =====================================================

    def initialize(self):

        self.setRect(
            QRectF(
                -self.SIZE / 2,
                -self.SIZE / 2,
                self.SIZE,
                self.SIZE,
            )
        )

        self.setBrush(
            QBrush(
                QColor("#00A8FF")
            )
        )

        self.setPen(
            QPen(
                QColor("#FFFFFF"),
                1,
            )
        )

        self.setZValue(
            10000
        )

        self.setFlag(
            QGraphicsRectItem.GraphicsItemFlag.ItemIgnoresTransformations,
            True,
        )

        self.setCursor(Qt.CursorShape.SizeAllCursor)

    # =====================================================
    # Helpers
    # =====================================================

    def set_position(

        self,

        x,

        y,

    ):

        self.setPos(
            x,
            y,
        )


class ResizeHandle(Handle):
    """Compatibility name for the eight resize handles."""

    CURSORS = {
        HandleType.TOP_LEFT: Qt.CursorShape.SizeFDiagCursor,
        HandleType.BOTTOM_RIGHT: Qt.CursorShape.SizeFDiagCursor,
        HandleType.TOP_RIGHT: Qt.CursorShape.SizeBDiagCursor,
        HandleType.BOTTOM_LEFT: Qt.CursorShape.SizeBDiagCursor,
        HandleType.TOP: Qt.CursorShape.SizeVerCursor,
        HandleType.BOTTOM: Qt.CursorShape.SizeVerCursor,
        HandleType.LEFT: Qt.CursorShape.SizeHorCursor,
        HandleType.RIGHT: Qt.CursorShape.SizeHorCursor,
    }

    def __init__(self, handle_type, parent=None):
        super().__init__(handle_type, parent)
        self.setCursor(self.CURSORS[handle_type])


class RotateHandle(QGraphicsEllipseItem):
    """Circular rotation handle displayed above the selection."""

    SIZE = 14

    def __init__(self, parent=None):
        super().__init__(parent)
        self.handle_type = HandleType.ROTATE
        self.setRect(-self.SIZE / 2, -self.SIZE / 2, self.SIZE, self.SIZE)
        self.setBrush(QBrush(QColor("#00A8FF")))
        self.setPen(QPen(QColor("#FFFFFF"), 2))
        self.setZValue(10001)
        self.setFlag(
            QGraphicsEllipseItem.GraphicsItemFlag.ItemIgnoresTransformations,
            True,
        )
        self.setCursor(Qt.CursorShape.CrossCursor)
