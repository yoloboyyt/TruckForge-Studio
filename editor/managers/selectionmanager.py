"""
========================================================
ETS2 AI Skin Studio V3

Selection Manager

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QObject, Signal

from editor.layers.layer import Layer
from app.developer_diagnostics import DeveloperDiagnosticsService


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
        return tuple(self._selection)

    @property
    def current(self):

        if not self._selection:
            return None

        return self._selection[-1]

    @property
    def active_layer(self):
        return self.current

    @property
    def count(self):

        return len(self._selection)

    @property
    def has_selection(self):

        return len(self._selection) > 0

    # =====================================================
    # Public
    # =====================================================

    def select(self, layer: Layer, append=False, toggle=False):
        if toggle and layer in self._selection:
            self.remove(layer)
            return
        changed = False
        if not append:
            for selected in tuple(self._selection):
                if selected is not layer:
                    selected.deselect()
                    self._selection.remove(selected)
                    changed = True
        if layer not in self._selection:
            self._selection.append(layer)
            layer.select()
            changed = True
        if changed:
            DeveloperDiagnosticsService.log("LAYERS", "Layer geselecteerd", layer=layer.name)
            self.selectionChanged.emit()

    def add(self, layer: Layer):
        self.select(layer, append=True)

    def remove(self, layer: Layer):

        if layer not in self._selection:
            DeveloperDiagnosticsService.log("WARNINGS", "Layer bestaat niet in selectie", layer=getattr(layer, "name", None))
            return

        self._selection.remove(layer)

        layer.deselect()
        DeveloperDiagnosticsService.log("LAYERS", "Layer gedeselecteerd", layer=layer.name)

        self.selectionChanged.emit()

    def clear(self):
        if not self._selection:
            return
        for layer in self._selection:

            layer.deselect()
            DeveloperDiagnosticsService.log("LAYERS", "Layer gedeselecteerd", layer=layer.name)

        self._selection.clear()

        self.selectionChanged.emit()

    def set(self, layers, active=None):
        ordered = []
        for layer in layers:
            if layer not in ordered:
                ordered.append(layer)
        if active in ordered:
            ordered.remove(active)
            ordered.append(active)
        if ordered == self._selection:
            return
        for layer in self._selection:
            if layer not in ordered:
                layer.deselect()
        for layer in ordered:
            layer.select()
        self._selection = ordered
        self.selectionChanged.emit()

    # =====================================================
    # Helpers
    # =====================================================

    def is_selected(self, layer):

        return layer in self._selection

    @property
    def editable(self):
        return tuple(layer for layer in self._selection if not layer.locked)
