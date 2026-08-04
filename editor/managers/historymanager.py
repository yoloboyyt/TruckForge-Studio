from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from PySide6.QtCore import QPointF
from PySide6.QtGui import QTransform


class Command(Protocol):
    description: str
    def undo(self) -> None: ...
    def redo(self) -> None: ...


@dataclass(frozen=True, slots=True)
class TransformState:
    position: QPointF
    rotation: float
    scale_x: float
    scale_y: float

    @classmethod
    def capture(cls, layer):
        return cls(QPointF(layer.position), layer.rotation, layer.scale_x, layer.scale_y)


@dataclass(slots=True)
class TransformCommand:
    layer: object
    before: TransformState
    after: TransformState
    description: str = "Transformeer laag"

    def undo(self): self._apply(self.before)
    def redo(self): self._apply(self.after)

    def _apply(self, state):
        self.layer.position = QPointF(state.position)
        self.layer.rotation = state.rotation
        self.layer.scale_x = state.scale_x
        self.layer.scale_y = state.scale_y
        item = self.layer.graphics_item
        if item is not None:
            item.setPos(state.position); item.setRotation(state.rotation)
            item.setTransform(QTransform.fromScale(state.scale_x, state.scale_y))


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
        if not self.undo_stack: return None
        command = self.undo_stack.pop(); command.undo(); self.redo_stack.append(command); return command

    def redo(self) -> Command | None:
        if not self.redo_stack: return None
        command = self.redo_stack.pop(); command.redo(); self.undo_stack.append(command); return command

    def clear(self): self.undo_stack.clear(); self.redo_stack.clear()
    def can_undo(self): return bool(self.undo_stack)
    def can_redo(self): return bool(self.redo_stack)
