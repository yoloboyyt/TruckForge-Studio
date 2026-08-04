"""
========================================================
ETS2 AI Skin Studio V3

Selection Manager

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QObject, Signal

from editor.layers.layer import Layer


class SelectionManager(QObject):

    # =====================================================
    # Signals
    # =====================================================

    selectionChanged = Signal()

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self):

        super().__init__()

        self._selection: list[Layer] = []

    # =====================================================
    # Properties
    # =====================================================

    @property
    def selection(self):

        return self._selection

    @property
    def current(self):

        if not self._selection:
            return None

        return self._selection[-1]

    @property
    def count(self):

        return len(self._selection)

    @property
    def has_selection(self):

        return len(self._selection) > 0

    # =====================================================
    # Public
    # =====================================================

    def select(self, layer: Layer):

        self.clear()

        self._selection.append(layer)

        layer.select()

        self.selectionChanged.emit()

    def add(self, layer: Layer):

        if layer in self._selection:
            return

        self._selection.append(layer)

        layer.select()

        self.selectionChanged.emit()

    def remove(self, layer: Layer):

        if layer not in self._selection:
            return

        self._selection.remove(layer)

        layer.deselect()

        self.selectionChanged.emit()

    def clear(self):

        for layer in self._selection:

            layer.deselect()

        self._selection.clear()

        self.selectionChanged.emit()

    # =====================================================
    # Helpers
    # =====================================================

    def is_selected(self, layer):

        return layer in self._selection
