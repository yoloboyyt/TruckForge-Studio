"""
========================================================
ETS2 AI Skin Studio V3

Grid

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPen


class Grid:

    def __init__(self):

        self.enabled = True

        self.size = 50

        self.snap_enabled = False

        self.pixel_snap_enabled = True

        self.smart_guides_enabled = False

        self.guide_tolerance = 6.0

        self.color = QColor(55, 55, 55)

    def draw(self, painter: QPainter, rect: QRectF):

        if not self.enabled:
            return

        pen = QPen(self.color)

        painter.setPen(pen)

        left = int(rect.left()) - (int(rect.left()) % self.size)
        top = int(rect.top()) - (int(rect.top()) % self.size)

        x = left

        while x < rect.right():

            painter.drawLine(
                x,
                rect.top(),
                x,
                rect.bottom(),
            )

            x += self.size

        y = top

        while y < rect.bottom():

            painter.drawLine(
                rect.left(),
                y,
                rect.right(),
                y,
            )

            y += self.size

    def snap_delta(self, origin, delta, guide_points=()):
        """Return a stable move delta; guide points keep smart guides pluggable."""
        target = QPointF(origin + delta)
        if self.snap_enabled and self.size > 0:
            target.setX(round(target.x() / self.size) * self.size)
            target.setY(round(target.y() / self.size) * self.size)
        if self.smart_guides_enabled:
            target = self._snap_to_guides(target, guide_points)
        if self.pixel_snap_enabled:
            target.setX(round(target.x()))
            target.setY(round(target.y()))
        return target - origin

    def _snap_to_guides(self, target, guide_points):
        snapped = QPointF(target)
        x_candidates = [point.x() for point in guide_points]
        y_candidates = [point.y() for point in guide_points]
        if x_candidates:
            nearest_x = min(x_candidates, key=lambda value: abs(value - target.x()))
            if abs(nearest_x - target.x()) <= self.guide_tolerance:
                snapped.setX(nearest_x)
        if y_candidates:
            nearest_y = min(y_candidates, key=lambda value: abs(value - target.y()))
            if abs(nearest_y - target.y()) <= self.guide_tolerance:
                snapped.setY(nearest_y)
        return snapped
