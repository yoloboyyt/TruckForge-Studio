"""
========================================================
ETS2 AI Skin Studio V3

Grid

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QPainter, QPen


class Grid:

    def __init__(self):

        self.enabled = True

        self.size = 50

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
