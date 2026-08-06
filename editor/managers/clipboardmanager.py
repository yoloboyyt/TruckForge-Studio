from __future__ import annotations

from PySide6.QtCore import QPointF

from editor.layers.layer_factory import LayerFactory
from editor.managers.historymanager import LayerStackCommand
from editor.managers.transformmanager import TransformState, apply_transform_state


class ClipboardManager:
    """Detached layer snapshots and atomic object lifecycle operations."""

    PASTE_OFFSET = QPointF(12, 12)

    def __init__(self, selection, history):
        self.selection = selection
        self.history = history
        self._buffer = ()
        self._paste_count = 0

    @property
    def has_content(self):
        return bool(self._buffer)

    def copy(self, layers):
        sources = self._unique(layers)
        if not sources:
            return 0
        self._buffer = tuple(LayerFactory.clone(layer) for layer in sources)
        self._paste_count = 0
        return len(self._buffer)

    def paste(self, layer_manager, *, in_place=False):
        if not self._buffer:
            return ()
        self._paste_count += 1
        offset = QPointF() if in_place else self.PASTE_OFFSET * self._paste_count
        clones = tuple(self._clone_for_insert(layer, offset) for layer in self._buffer)
        return self._insert(layer_manager, clones, "Plak lagen")

    def duplicate(self, layer_manager, layers):
        sources = self._unique(layers)
        if not sources:
            return ()
        clones = tuple(self._clone_for_insert(layer, self.PASTE_OFFSET) for layer in sources)
        return self._insert(layer_manager, clones, "Dupliceer lagen")

    def cut(self, layer_manager, layers):
        sources = tuple(layer for layer in self._unique(layers) if layer_manager.contains(layer))
        if not sources:
            return ()
        self.copy(sources)
        self._remove(layer_manager, sources, "Knip lagen")
        return sources

    def delete(self, layer_manager, layers):
        sources = tuple(layer for layer in self._unique(layers) if layer_manager.contains(layer))
        if not sources:
            return ()
        self._remove(layer_manager, sources, "Verwijder lagen")
        return sources

    def _clone_for_insert(self, source, offset):
        clone = LayerFactory.clone(source)
        clone.name = self._copy_name(source.name)
        state = TransformState.capture(source)
        apply_transform_state(
            clone,
            TransformState(
                state.position + offset, state.rotation, state.scale_x, state.scale_y
            ),
        )
        return clone

    def _insert(self, layer_manager, clones, description):
        before_layers = tuple(layer_manager.all())
        before_selection = self.selection.selection
        used_names = {layer.name for layer in before_layers}
        for clone in clones:
            clone.name = self._available_name(clone.name, used_names)
            used_names.add(clone.name)
            layer_manager.add(clone)
        self.selection.set(clones, active=clones[-1])
        self._push(
            layer_manager, before_layers, tuple(layer_manager.all()),
            before_selection, clones, description,
        )
        return clones

    def _remove(self, layer_manager, layers, description):
        before_layers = tuple(layer_manager.all())
        before_selection = self.selection.selection
        first_index = min(before_layers.index(layer) for layer in layers)
        for layer in layers:
            layer_manager.remove(layer)
        remaining = tuple(layer_manager.all())
        fallback = ()
        if remaining:
            fallback = (remaining[min(first_index, len(remaining) - 1)],)
        self.selection.set(fallback)
        self._push(
            layer_manager, before_layers, remaining,
            before_selection, fallback, description,
        )

    def _push(
        self, manager, before_layers, after_layers,
        before_selection, after_selection, description,
    ):
        self.history.push(
            LayerStackCommand(
                manager, self.selection, before_layers, after_layers,
                before_selection, after_selection, description,
            )
        )

    @staticmethod
    def _copy_name(name):
        return f"{name} kopie"

    @staticmethod
    def _available_name(preferred, used):
        if preferred not in used:
            return preferred
        number = 2
        while f"{preferred} {number}" in used:
            number += 1
        return f"{preferred} {number}"

    @staticmethod
    def _unique(layers):
        unique = []
        for layer in layers:
            if not any(existing is layer for existing in unique):
                unique.append(layer)
        return tuple(unique)
