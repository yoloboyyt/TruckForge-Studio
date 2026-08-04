"""
========================================================
ETS2 AI Skin Studio V3

Image Item

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QRectF

from PySide6.QtGui import (
    QPainter,
    QPixmap,
)

from PySide6.QtWidgets import (
    QGraphicsPixmapItem,
)


class ImageItem(QGraphicsPixmapItem):

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, layer):

        super().__init__()

        self.layer = layer

        self.setPixmap(layer.pixmap)

        self.initialize()

    # =====================================================
    # Initialize
    # =====================================================

    def initialize(self):

        self.setPos(
            self.layer.position
        )

        self.setRotation(
            self.layer.rotation
        )

        self.setOpacity(
            self.layer.opacity
        )

        self.setVisible(
            self.layer.visible
        )

        self.setZValue(
            self.layer.z_index
        )

        self.setScale(
            self.layer.scale_x
        )

        self.layer.graphics_item = self

    # =====================================================
    # Update
    # =====================================================

    def sync(self):

        self.setPos(
            self.layer.position
        )

        self.setRotation(
            self.layer.rotation
        )

        self.setOpacity(
            self.layer.opacity
        )

        self.setVisible(
            self.layer.visible
        )

        self.setZValue(
            self.layer.z_index
        )

        self.setScale(
            self.layer.scale_x
        )

    # =====================================================
    # Helpers
    # =====================================================

    @property
    def size(self):

        return self.pixmap().size()

    @property
    def width(self):

        return self.pixmap().width()

    @property
    def height(self):

        return self.pixmap().height()

    def boundingRect(self):

        return QRectF(
            self.pixmap().rect()
        )

    # =====================================================
    # Paint
    # =====================================================

    def paint(

        self,

        painter,

        option,

        widget=None,

    ):

        painter.setRenderHint(
            QPainter.SmoothPixmapTransform,
            True,
        )

        super().paint(
            painter,
            option,
            widget,
        )
