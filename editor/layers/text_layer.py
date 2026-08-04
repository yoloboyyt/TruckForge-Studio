from __future__ import annotations

from PySide6.QtGui import (
    QColor,
    QFont,
)

from editor.layers.layer import Layer


class TextLayer(Layer):

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, text="New Text"):

        super().__init__()

        self.type = LayerType.TEXT

        self.name = "Text"

        # -------------------------------------------------
        # Content
        # -------------------------------------------------

        self.text = text

        # -------------------------------------------------
        # Font
        # -------------------------------------------------

        self.font_family = "Arial"

        self.font_size = 48

        self.bold = False

        self.italic = False

        self.underline = False

        self.font = QFont(
            self.font_family,
            self.font_size,
        )

        # -------------------------------------------------
        # Colors
        # -------------------------------------------------

        self.color = QColor("white")

        self.outline_color = QColor("black")

        self.outline_width = 0

        # -------------------------------------------------
        # Alignment
        # -------------------------------------------------

        self.alignment = "center"

    # =====================================================
    # Helpers
    # =====================================================

    def set_text(self, text):

        self.text = text

    def set_font(self, family, size):

        self.font_family = family

        self.font_size = size

        self.font = QFont(
            family,
            size,
        )

    def set_color(self, color):

        self.color = QColor(color)

    def set_outline(self, color, width):

        self.outline_color = QColor(color)

        self.outline_width = width
