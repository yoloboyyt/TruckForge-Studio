from PySide6.QtCore import QObject, Signal


class LayerManager(QObject):
    """Owns the ordered layer collection and its active layer."""

    layerAdded = Signal(object)
    layerRemoved = Signal(object)
    layerMoved = Signal()
    layerSelected = Signal(object)
    layersCleared = Signal()

    def __init__(self):
        super().__init__()
        self.layers = []
        self.selected_layer = None

    def add(self, layer):
        if layer in self.layers:
            return
        self.layers.append(layer)
        self._sync_z_indices()
        self.layerAdded.emit(layer)

    def remove(self, layer):
        if layer not in self.layers:
            return
        self.layers.remove(layer)
        self._sync_z_indices()
        if self.selected_layer is layer:
            self.selected_layer = None
            self.layerSelected.emit(None)
        self.layerRemoved.emit(layer)

    def clear(self):
        self.layers.clear()
        self.selected_layer = None
        self.layersCleared.emit()
        self.layerSelected.emit(None)

    def select(self, layer):
        if layer not in self.layers:
            return
        self.selected_layer = layer
        self.layerSelected.emit(layer)

    def clear_selection(self):
        self.selected_layer = None
        self.layerSelected.emit(None)

    def move_up(self, layer):
        if layer not in self.layers:
            return
        index = self.layers.index(layer)
        if index < len(self.layers) - 1:
            self.layers[index], self.layers[index + 1] = (
                self.layers[index + 1],
                self.layers[index],
            )
            self._sync_z_indices()
            self.layerMoved.emit()

    def move_down(self, layer):
        if layer not in self.layers:
            return
        index = self.layers.index(layer)
        if index > 0:
            self.layers[index], self.layers[index - 1] = (
                self.layers[index - 1],
                self.layers[index],
            )
            self._sync_z_indices()
            self.layerMoved.emit()

    def all(self):
        return list(self.layers)

    def count(self):
        return len(self.layers)

    def contains(self, layer):
        return layer in self.layers

    def get(self, index):
        if 0 <= index < len(self.layers):
            return self.layers[index]
        return None

    def _sync_z_indices(self):
        for index, layer in enumerate(self.layers):
            layer.z_index = index
            if layer.graphics_item is not None:
                layer.graphics_item.setZValue(index)
