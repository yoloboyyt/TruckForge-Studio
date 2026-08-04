from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush
from PySide6.QtWidgets import QGraphicsScene


class Scene(QGraphicsScene):

    def __init__(self, parent=None):

        super().__init__(parent)

        # Achtergrondkleur
        self.setBackgroundBrush(
            QBrush(
                QColor(45, 45, 45)
            )
        )

        # Groot werkgebied
        self.setSceneRect(
            -5000,
            -5000,
            10000,
            10000
        )

    # -------------------------------------------------
    # Helpers
    # -------------------------------------------------

    def clear_images(self):

        for item in list(self.items()):

            self.removeItem(item)

    def image_items(self):

        from editor.core.imageitem import ImageItem

        return [
            item
            for item in self.items()
            if isinstance(item, ImageItem)
        ]
