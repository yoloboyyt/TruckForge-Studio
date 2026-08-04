"""
========================================================
ETS2 AI Skin Studio V3

Scene

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QBrush
from PySide6.QtWidgets import QGraphicsScene


class Scene(QGraphicsScene):

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, parent=None):

        super().__init__(parent)

        self._background = QColor("#1E1E1E")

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
            QBrush(self._background)
        )

    # =====================================================
    # Scene
    # =====================================================

    def clear_scene(self):

        self.clear()

    def reset(self):

        self.clear_scene()

        self.initialize()

    # =====================================================
    # Background
    # =====================================================

    def set_background(self, color):

        self._background = QColor(color)

        self.setBackgroundBrush(
            QBrush(self._background)
        )

    # =====================================================
    # Helpers
    # =====================================================

    @property
    def scene_size(self):

        return self._scene_size

    @property
    def item_count(self):

        return len(self.items())
