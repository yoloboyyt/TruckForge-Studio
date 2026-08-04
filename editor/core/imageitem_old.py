from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import (
    QPixmap,
    QTransform,
)
from PySide6.QtWidgets import (
    QGraphicsItem,
    QGraphicsPixmapItem,
)


class ImageItem(QGraphicsPixmapItem):

    # -------------------------------------------------
    # Constructor
    # -------------------------------------------------

    def __init__(self, pixmap: QPixmap):

        super().__init__(pixmap)

        self.setTransformationMode(
            Qt.TransformationMode.SmoothTransformation
        )

        self.setShapeMode(
            QGraphicsPixmapItem.ShapeMode.BoundingRectShape
        )

        self.setFlag(
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable,
            True,
        )

        self.setFlag(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable,
            False,
        )

        self.setFlag(
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges,
            True,
        )

        self.layer_name = "Image"

        self.locked = False

        self._scale_x = 1.0
        self._scale_y = 1.0

        self._rotation = 0.0

        self._opacity = 1.0

        self.setTransformOriginPoint(
            self.boundingRect().center()
        )

    # -------------------------------------------------
    # Geometry
    # -------------------------------------------------

    def current_width(self):

        return (
            self.pixmap().width()
            * abs(self._scale_x)
        )

    def current_height(self):

        return (
            self.pixmap().height()
            * abs(self._scale_y)
        )

    def bounding_box(self):

        return self.sceneBoundingRect()

    def center(self):

        return self.sceneBoundingRect().center()
    # -------------------------------------------------
    # Resize
    # -------------------------------------------------

    def resize_to(self, width: float, height: float):

        pix = self.pixmap()

        if pix.isNull():
            return

        width = max(10.0, float(width))
        height = max(10.0, float(height))

        self._scale_x = width / pix.width()
        self._scale_y = height / pix.height()

        self._update_transform()

    def resize_keep_ratio(self, width: float):

        pix = self.pixmap()

        if pix.isNull():
            return

        ratio = pix.height() / pix.width()

        self.resize_to(
            width,
            width * ratio
        )

    # -------------------------------------------------
    # Scale
    # -------------------------------------------------

    def scale_x(self):

        return self._scale_x

    def scale_y(self):

        return self._scale_y

    def set_scale(self, sx, sy=None):

        if sy is None:
            sy = sx

        self._scale_x = float(sx)
        self._scale_y = float(sy)

        self._update_transform()

    # -------------------------------------------------
    # Rotation
    # -------------------------------------------------

    def rotation_value(self):

        return self._rotation

    def set_rotation(self, angle):

        self._rotation = float(angle)

        self._update_transform()

    # -------------------------------------------------
    # Opacity
    # -------------------------------------------------

    def opacity_value(self):

        return self._opacity

    def set_opacity_value(self, value):

        self._opacity = max(
            0.0,
            min(
                1.0,
                float(value)
            )
        )

        self.setOpacity(self._opacity)

    # -------------------------------------------------
    # Flip
    # -------------------------------------------------

    def flip_horizontal(self):

        self._scale_x *= -1

        self._update_transform()

    def flip_vertical(self):

        self._scale_y *= -1

        self._update_transform()

    # -------------------------------------------------
    # Internal
    # -------------------------------------------------

    def _update_transform(self):

        transform = QTransform()

        transform.scale(
            self._scale_x,
            self._scale_y
        )

        transform.rotate(
            self._rotation
        )

        self.setTransform(transform)
    # -------------------------------------------------
    # Lock
    # -------------------------------------------------

    def set_locked(self, locked: bool):

        self.locked = bool(locked)

        self.setFlag(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable,
            not self.locked
        )

    def is_locked(self):

        return self.locked

    # -------------------------------------------------
    # Selection
    # -------------------------------------------------

    def is_selected(self):

        return self.isSelected()

    # -------------------------------------------------
    # Information
    # -------------------------------------------------

    def width(self):

        return self.current_width()

    def height(self):

        return self.current_height()

    def size(self):

        return (
            self.current_width(),
            self.current_height()
        )

    # -------------------------------------------------
    # Reset
    # -------------------------------------------------

    def reset_transform(self):

        self._scale_x = 1.0
        self._scale_y = 1.0

        self._rotation = 0.0

        self._opacity = 1.0

        self.setOpacity(1.0)

        self._update_transform()

    # -------------------------------------------------
    # Item Change
    # -------------------------------------------------

    def itemChange(self, change, value):

        return super().itemChange(change, value)

    # -------------------------------------------------
    # Debug
    # -------------------------------------------------

    def __repr__(self):

        return (
            f"<ImageItem "
            f"x={self.x():.1f} "
            f"y={self.y():.1f} "
            f"w={self.current_width():.1f} "
            f"h={self.current_height():.1f}>"
        )
