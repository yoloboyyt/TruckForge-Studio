import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication

from editor.layers.layer_factory import LayerFactory
from editor.managers.clipboardmanager import ClipboardManager
from editor.managers.historymanager import HistoryManager
from editor.managers.layermanager import LayerManager
from editor.managers.selectionmanager import SelectionManager


class ClipboardWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.layers = LayerManager()
        self.selection = SelectionManager()
        self.history = HistoryManager()
        self.clipboard = ClipboardManager(self.selection, self.history)

    @staticmethod
    def layer(name, position):
        layer = LayerFactory.blank(20, 10, name)
        layer.pixmap.fill(QColor("#d9a514"))
        layer.position = QPointF(position)
        return layer

    def test_multilayer_copy_paste_preserves_state_and_selects_clones(self):
        first = self.layer("Cabine", QPointF(10, 20))
        second = self.layer("Accent", QPointF(40, 50))
        first.rotation, first.scale_x, first.scale_y = 18, 1.4, 0.8
        first.opacity, first.locked, first.visible = 0.65, True, False
        self.layers.add(first)
        self.layers.add(second)
        self.selection.set((first, second), active=second)

        self.assertEqual(self.clipboard.copy(self.selection.selection), 2)
        self.assertFalse(self.history.can_undo())
        pasted = self.clipboard.paste(self.layers)

        self.assertEqual(len(pasted), 2)
        self.assertEqual(self.selection.selection, pasted)
        self.assertEqual(pasted[0].position, QPointF(22, 32))
        self.assertEqual((pasted[0].rotation, pasted[0].scale_x, pasted[0].scale_y), (18, 1.4, 0.8))
        self.assertEqual((pasted[0].opacity, pasted[0].locked, pasted[0].visible), (0.65, True, False))
        self.assertEqual(pasted[0].name, "Cabine kopie")
        self.assertEqual(len(self.history.undo_stack), 1)

        self.history.undo()
        self.assertEqual(self.layers.all(), [first, second])
        self.assertEqual(self.selection.selection, (first, second))
        self.history.redo()
        self.assertEqual(self.layers.all(), [first, second, *pasted])
        self.assertEqual(self.selection.selection, pasted)

    def test_clipboard_pixmaps_are_independent_and_paste_in_place_is_exact(self):
        source = self.layer("Bron", QPointF(17.5, 28.5))
        self.layers.add(source)
        self.selection.set((source,))
        self.clipboard.copy((source,))

        pasted = self.clipboard.paste(self.layers, in_place=True)[0]
        pasted.pixmap.fill(QColor("#335f8a"))

        self.assertEqual(pasted.position, source.position)
        self.assertNotEqual(
            pasted.pixmap.toImage().pixelColor(0, 0),
            source.pixmap.toImage().pixelColor(0, 0),
        )
        repeated = self.clipboard.paste(self.layers, in_place=True)[0]
        self.assertEqual((pasted.name, repeated.name), ("Bron kopie", "Bron kopie 2"))

    def test_cut_is_one_command_and_redo_removes_same_layers(self):
        first = self.layer("Een", QPointF())
        second = self.layer("Twee", QPointF(20, 0))
        survivor = self.layer("Drie", QPointF(40, 0))
        for layer in (first, second, survivor):
            self.layers.add(layer)
        self.selection.set((first, second), active=second)

        self.clipboard.cut(self.layers, self.selection.selection)

        self.assertEqual(self.layers.all(), [survivor])
        self.assertEqual(self.selection.selection, (survivor,))
        self.assertTrue(self.clipboard.has_content)
        self.assertEqual(len(self.history.undo_stack), 1)
        self.history.undo()
        self.assertEqual(self.layers.all(), [first, second, survivor])
        self.assertEqual(self.selection.selection, (first, second))
        self.history.redo()
        self.assertEqual(self.layers.all(), [survivor])

    def test_duplicate_and_delete_are_each_one_atomic_batch(self):
        first = self.layer("Een", QPointF(2, 3))
        second = self.layer("Twee", QPointF(12, 13))
        for layer in (first, second):
            self.layers.add(layer)
        self.selection.set((first, second), active=second)

        duplicates = self.clipboard.duplicate(self.layers, self.selection.selection)
        self.assertEqual(len(duplicates), 2)
        self.assertEqual(len(self.history.undo_stack), 1)
        self.assertEqual(duplicates[0].position, QPointF(14, 15))

        self.clipboard.delete(self.layers, duplicates)
        self.assertEqual(len(self.history.undo_stack), 2)
        self.assertEqual(self.layers.all(), [first, second])
        self.history.undo()
        self.assertEqual(self.layers.all(), [first, second, *duplicates])
        self.history.redo()
        self.assertEqual(self.layers.all(), [first, second])


if __name__ == "__main__":
    unittest.main()
