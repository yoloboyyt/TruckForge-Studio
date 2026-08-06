from PySide6.QtCore import QObject, Signal
from app.developer_diagnostics import DeveloperDiagnosticsService
from editor.managers.historymanager import LayerStackCommand, LayerState


class LayerManager(QObject):
    """Owns the ordered layer collection and its active layer."""

    layerAdded = Signal(object)
    layerRemoved = Signal(object)
    layerMoved = Signal()
    layersCleared = Signal()

    def __init__(self):
        super().__init__()
        self.layers = []

    def add(self, layer):
        if layer in self.layers:
            DeveloperDiagnosticsService.log("WARNINGS", "Layer bestaat al", layer=getattr(layer, "name", None))
            return
        self.layers.append(layer)
        self._sync_z_indices()
        self.layerAdded.emit(layer)
        DeveloperDiagnosticsService.log("LAYERS", "Layer toegevoegd", layer=layer.name)

    def remove(self, layer):
        if layer not in self.layers:
            DeveloperDiagnosticsService.log("WARNINGS", "Layer bestaat niet", layer=getattr(layer, "name", None))
            return
        self.layers.remove(layer)
        self._sync_z_indices()
        self.layerRemoved.emit(layer)
        DeveloperDiagnosticsService.log("LAYERS", "Layer verwijderd", layer=layer.name)

    def clear(self):
        DeveloperDiagnosticsService.log("LAYERS", "Layers gewist", count=len(self.layers))
        self.layers.clear()
        self.layersCleared.emit()

    def replace_all(self, layers):
        """Atomically replace stack order for history-backed object operations."""
        self.layers = list(layers)
        self._sync_z_indices()
        self.layerMoved.emit()

    def add_atomic(self, layer, history, selection, *, select=True):
        return self._atomic(
            history, selection, "Voeg laag toe",
            lambda: self.add(layer),
            after_selection=(layer,) if select else selection.selection,
        )

    def rename_atomic(self, layer, name, history, selection):
        name = str(name).strip()
        if not name or not self.contains(layer) or name == layer.name:
            return False
        return self._atomic(
            history, selection, "Hernoem laag", lambda: setattr(layer, "name", name)
        )

    def set_opacity_atomic(self, layers, value, history, selection):
        value = max(0.0, min(1.0, float(value)))
        targets = self._contained(layers)
        if not targets or all(layer.opacity == value for layer in targets):
            return False
        return self._atomic(
            history, selection, "Wijzig laagdekking",
            lambda: [setattr(layer, "opacity", value) for layer in targets],
        )

    def set_blend_mode_atomic(self, layers, mode, history, selection):
        mode = str(mode).lower()
        if mode not in {"normal", "multiply", "screen", "overlay"}:
            return False
        targets = self._contained(layers)
        if not targets or all(layer.blend_mode == mode for layer in targets):
            return False
        return self._atomic(
            history, selection, "Wijzig overvloeimodus",
            lambda: [setattr(layer, "blend_mode", mode) for layer in targets],
        )

    def set_visibility_atomic(self, layers, visible, history, selection):
        targets = self._contained(layers)
        visible = bool(visible)
        if not targets or all(layer.visible == visible for layer in targets):
            return False
        return self._atomic(
            history, selection, "Wijzig laagzichtbaarheid",
            lambda: [setattr(layer, "visible", visible) for layer in targets],
        )

    def set_locked_atomic(self, layers, locked, history, selection):
        targets = self._contained(layers)
        locked = bool(locked)
        if not targets or all(layer.locked == locked for layer in targets):
            return False
        after = tuple(layer for layer in selection.selection if not (locked and layer in targets))
        return self._atomic(
            history, selection, "Wijzig laagvergrendeling",
            lambda: [setattr(layer, "locked", locked) for layer in targets],
            after_selection=after,
        )

    def reorder_atomic(self, ordered_layers, history, selection):
        ordered = list(ordered_layers)
        if len(ordered) != len(self.layers) or {id(x) for x in ordered} != {id(x) for x in self.layers}:
            return False
        if all(left is right for left, right in zip(ordered, self.layers)):
            return False
        return self._atomic(
            history, selection, "Herschik lagen", lambda: self.replace_all(ordered)
        )

    def move_atomic(self, layers, direction, history, selection):
        targets = self._contained(layers)
        if not targets or direction not in {-1, 1}:
            return False
        ordered = list(self.layers)
        indices = sorted((ordered.index(layer) for layer in targets), reverse=direction > 0)
        changed = False
        for index in indices:
            destination = index + direction
            if 0 <= destination < len(ordered) and ordered[destination] not in targets:
                ordered[index], ordered[destination] = ordered[destination], ordered[index]
                changed = True
        return self.reorder_atomic(ordered, history, selection) if changed else False

    def children_of(self, group_id):
        """Stable grouping seam; actual group layers remain a future feature."""
        return tuple(layer for layer in self.layers if layer.parent_group_id == group_id)

    def _atomic(
        self, history, selection, description, mutation, after_selection=None,
    ):
        before_layers = tuple(self.layers)
        before_selection = selection.selection
        before_states = tuple((layer, LayerState.capture(layer)) for layer in before_layers)
        mutation()
        if after_selection is not None:
            selection.set(after_selection)
        after_layers = tuple(self.layers)
        after_states = tuple((layer, LayerState.capture(layer)) for layer in after_layers)
        history.push(LayerStackCommand(
            self, selection, before_layers, after_layers,
            before_selection, selection.selection, description,
            before_states, after_states,
        ))
        return True

    def _contained(self, layers):
        return tuple(layer for layer in layers if self.contains(layer))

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
            DeveloperDiagnosticsService.log("LAYERS", "Layer verplaatst", layer=layer.name, direction="up")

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
            DeveloperDiagnosticsService.log("LAYERS", "Layer verplaatst", layer=layer.name, direction="down")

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
