import unittest

from PySide6.QtCore import QPointF

from editor.layers.layer import Layer
from editor.managers.historymanager import HistoryManager, TransformCommand, TransformState


class EditorHistoryTests(unittest.TestCase):
    def test_transform_command_undo_and_redo(self):
        layer = Layer()
        before = TransformState.capture(layer)
        layer.position = QPointF(25, 40); layer.rotation = 90; layer.scale_x = 2; layer.scale_y = 1.5
        after = TransformState.capture(layer)
        history = HistoryManager(); history.push(TransformCommand(layer, before, after))
        history.undo()
        self.assertEqual(layer.position, QPointF())
        self.assertEqual(layer.rotation, 0)
        history.redo()
        self.assertEqual(layer.position, QPointF(25, 40))
        self.assertEqual(layer.rotation, 90)

    def test_history_limit_is_enforced(self):
        layer = Layer(); history = HistoryManager(limit=2)
        state = TransformState.capture(layer)
        for _ in range(3): history.push(TransformCommand(layer, state, state))
        self.assertEqual(len(history.undo_stack), 2)


if __name__ == "__main__": unittest.main()
