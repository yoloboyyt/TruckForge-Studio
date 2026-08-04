from __future__ import annotations

from editor.layers.layer import Layer
from editor.layers.types import LayerType


class GroupLayer(Layer):

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, name="Group"):

        super().__init__()

        self.type = LayerType.GROUP

        self.name = name

        self.children: list[Layer] = []

        self.expanded = True

    # =====================================================
    # Children
    # =====================================================

    def add(self, layer):

        if layer not in self.children:

            self.children.append(layer)

    def remove(self, layer):

        if layer in self.children:

            self.children.remove(layer)

    def clear(self):

        self.children.clear()

    # =====================================================
    # Helpers
    # =====================================================

    @property
    def count(self):

        return len(self.children)

    def contains(self, layer):

        return layer in self.children

    def expand(self):

        self.expanded = True

    def collapse(self):

        self.expanded = False
