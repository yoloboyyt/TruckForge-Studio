from __future__ import annotations

from editor.layers.layer import Layer
from editor.layers.types import LayerType


class ShapeLayer(Layer):

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self):

        super().__init__()

        self.type = LayerType.SHAPE

        self.name = "Shape"

        # -------------------------------------------------
        # Shape
        # -------------------------------------------------

        self.shape = "rectangle"

        self.fill_color = "#FFFFFF"

        self.stroke_color = "#000000"

        self.stroke_width = 1

        self.radius = 0

    # =====================================================
    # Helpers
    # =====================================================

    def set_fill(self, color):

        self.fill_color = color

    def set_stroke(self, color, width):

        self.stroke_color = color

        self.stroke_width = width

    def set_shape(self, shape):

        self.shape = shape
