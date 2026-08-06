from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
from app.developer_diagnostics import DeveloperDiagnosticsService
from editor.managers.transformmanager import TransformCommand, TransformState
from PySide6.QtGui import QPixmap
from shiboken6 import isValid


class Command(Protocol):
    description: str
    def undo(self) -> None: ...
    def redo(self) -> None: ...


class PixelCommand:
    def __init__(self, layer, before, after, description="Bewerk pixels"):
        self.layer = layer
        self.before = QPixmap(before)
        self.after = QPixmap(after)
        self.description = description

    def undo(self):
        self._apply(self.before)

    def redo(self):
        self._apply(self.after)

    def _apply(self, pixmap):
        self.layer.pixmap = QPixmap(pixmap)
        item = self.layer.graphics_item
        if item is not None and isValid(item) and item.scene() is not None:
            item.setPixmap(self.layer.pixmap)


@dataclass(frozen=True, slots=True)
class LayerState:
    name: str
    opacity: float
    visible: bool
    locked: bool
    blend_mode: str
    parent_group_id: str | None

    @classmethod
    def capture(cls, layer):
        return cls(
            layer.name, layer.opacity, layer.visible, layer.locked,
            getattr(layer, "blend_mode", "normal"),
            getattr(layer, "parent_group_id", None),
        )

    def apply(self, layer):
        layer.name = self.name
        layer.opacity = self.opacity
        layer.visible = self.visible
        layer.locked = self.locked
        layer.blend_mode = self.blend_mode
        layer.parent_group_id = self.parent_group_id


class LayerStackCommand:
    """One atomic before/after state for paste, cut, duplicate, or delete."""

    requires_render = True

    def __init__(
        self, layers, selection, before_layers, after_layers,
        before_selection, after_selection, description,
        before_states=None, after_states=None,
    ):
        self.layers = layers
        self.selection = selection
        self.before_layers = tuple(before_layers)
        self.after_layers = tuple(after_layers)
        self.before_selection = tuple(before_selection)
        self.after_selection = tuple(after_selection)
        self.description = description
        self.before_states = tuple(before_states or (
            (layer, LayerState.capture(layer)) for layer in self.before_layers
        ))
        self.after_states = tuple(after_states or (
            (layer, LayerState.capture(layer)) for layer in self.after_layers
        ))

    def undo(self):
        self._apply(self.before_layers, self.before_selection, self.before_states)

    def redo(self):
        self._apply(self.after_layers, self.after_selection, self.after_states)

    def _apply(self, layers, selection, states):
        for layer, state in states:
            state.apply(layer)
        self.layers.replace_all(layers)
        self.selection.set(layer for layer in selection if self.layers.contains(layer))

class HistoryManager:
    def __init__(self, limit: int = 200):
        self.limit = limit
        self.undo_stack: list[Command] = []
        self.redo_stack: list[Command] = []

    def push(self, command: Command) -> None:
        self.undo_stack.append(command)
        if len(self.undo_stack) > self.limit: self.undo_stack.pop(0)
        self.redo_stack.clear()

    def undo(self) -> Command | None:
        if not self.undo_stack:
            DeveloperDiagnosticsService.log("WARNINGS", "Undo zonder geschiedenis")
            return None
        DeveloperDiagnosticsService.log("TOETSENBORD", "Undo")
        command = self.undo_stack.pop(); command.undo(); self.redo_stack.append(command); return command

    def redo(self) -> Command | None:
        if not self.redo_stack:
            DeveloperDiagnosticsService.log("WARNINGS", "Redo zonder geschiedenis")
            return None
        DeveloperDiagnosticsService.log("TOETSENBORD", "Redo")
        command = self.redo_stack.pop(); command.redo(); self.undo_stack.append(command); return command

    def clear(self): self.undo_stack.clear(); self.redo_stack.clear()
    def can_undo(self): return bool(self.undo_stack)
    def can_redo(self): return bool(self.redo_stack)
