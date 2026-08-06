import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QModelIndex, QPointF, Qt
from PySide6.QtGui import QColor
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QInputDialog

from editor.core.canvas_settings import CanvasSettings
from editor.core.scene import Scene
from editor.engine.render_engine import RenderEngine
from editor.layers.layer_factory import LayerFactory
from editor.managers.historymanager import HistoryManager
from editor.managers.layermanager import LayerManager
from editor.managers.selectionmanager import SelectionManager
from editor.project.project import Project
from ui.layerpanel import LayerPanel


class LayerSystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.layers = LayerManager()
        self.selection = SelectionManager()
        self.history = HistoryManager()

    @staticmethod
    def layer(name):
        layer = LayerFactory.blank(24, 16, name)
        layer.pixmap.fill(QColor("#d9a514"))
        return layer

    def add(self, *layers):
        for layer in layers:
            self.layers.add(layer)

    def test_new_layer_is_one_atomic_command(self):
        layer = self.layer("Nieuwe laag")

        self.layers.add_atomic(layer, self.history, self.selection)

        self.assertEqual(self.layers.all(), [layer])
        self.assertEqual(self.selection.selection, (layer,))
        self.assertEqual(len(self.history.undo_stack), 1)
        self.history.undo()
        self.assertEqual(self.layers.all(), [])
        self.history.redo()
        self.assertEqual(self.layers.all(), [layer])
        self.assertEqual(self.selection.selection, (layer,))

    def test_every_layer_property_is_atomic_and_symmetric(self):
        layer = self.layer("Bron")
        self.add(layer)
        self.selection.set((layer,))
        edits = (
            lambda: self.layers.rename_atomic(layer, "Nieuwe naam", self.history, self.selection),
            lambda: self.layers.set_opacity_atomic((layer,), 0.45, self.history, self.selection),
            lambda: self.layers.set_blend_mode_atomic((layer,), "multiply", self.history, self.selection),
            lambda: self.layers.set_visibility_atomic((layer,), False, self.history, self.selection),
            lambda: self.layers.set_locked_atomic((layer,), True, self.history, self.selection),
        )
        before = (layer.name, layer.opacity, layer.blend_mode, layer.visible, layer.locked)

        for edit in edits:
            self.assertTrue(edit())
        after = (layer.name, layer.opacity, layer.blend_mode, layer.visible, layer.locked)
        self.assertEqual(after, ("Nieuwe naam", 0.45, "multiply", False, True))
        self.assertEqual(len(self.history.undo_stack), 5)

        for _ in edits:
            self.history.undo()
        self.assertEqual(
            (layer.name, layer.opacity, layer.blend_mode, layer.visible, layer.locked),
            before,
        )
        for _ in edits:
            self.history.redo()
        self.assertEqual(
            (layer.name, layer.opacity, layer.blend_mode, layer.visible, layer.locked),
            after,
        )

    def test_multiselect_reorder_moves_as_stable_block(self):
        a, b, c, d = (self.layer(name) for name in "ABCD")
        self.add(a, b, c, d)
        self.selection.set((b, c), active=c)

        self.assertTrue(self.layers.move_atomic(
            (b, c), 1, self.history, self.selection
        ))

        self.assertEqual(self.layers.all(), [a, d, b, c])
        self.assertEqual(self.selection.selection, (b, c))
        self.assertEqual(len(self.history.undo_stack), 1)
        self.history.undo()
        self.assertEqual(self.layers.all(), [a, b, c, d])
        self.history.redo()
        self.assertEqual(self.layers.all(), [a, d, b, c])

    def test_drag_order_contract_is_atomic_and_panel_only_emits_intent(self):
        a, b, c = (self.layer(name) for name in "ABC")
        self.add(a, b, c)
        panel = LayerPanel()
        panel.set_layers(self.layers.all(), (b,))
        requested = []
        panel.orderRequested.connect(requested.append)

        self.assertTrue(panel.list.model().moveRow(
            QModelIndex(), 0, QModelIndex(), panel.list.count()
        ))
        self.assertTrue(requested)
        self.assertEqual(set(map(id, requested[-1])), {id(a), id(b), id(c)})
        self.assertEqual(self.history.undo_stack, [])

        self.layers.reorder_atomic(
            requested[-1], self.history, self.selection
        )
        self.assertEqual(len(self.history.undo_stack), 1)

    def test_layer_cards_support_ctrl_shift_keyboard_and_live_thumbnail(self):
        a, b, c = (self.layer(name) for name in "ABC")
        panel = LayerPanel()
        panel.show()
        panel.set_layers((a, b, c), (b,))
        middle = panel.list.item(1)
        bottom = panel.list.item(2)

        panel._select_card(bottom, Qt.KeyboardModifier.ShiftModifier)
        self.assertEqual(set(map(id, panel.selected_layers())), {id(a), id(b)})
        panel._select_card(middle, Qt.KeyboardModifier.ControlModifier)
        self.assertEqual(panel.selected_layers(), (a,))

        panel.list.setCurrentRow(0)
        QTest.keyClick(panel.list, Qt.Key.Key_Down)
        self.assertEqual(panel.list.currentRow(), 1)

        a.pixmap.fill(QColor("#335f8a"))
        panel.set_layers((a, b, c), (a,))
        row = panel.list.itemWidget(panel.list.item(2))
        preview = row.findChild(QLabel, "TFLayerThumbnail").pixmap()
        self.assertEqual(preview.toImage().pixelColor(preview.width() // 2, preview.height() // 2), QColor("#335f8a"))
        panel.close()

    def test_double_click_rename_emits_intent_without_mutating_layer(self):
        layer = self.layer("Oud")
        panel = LayerPanel()
        panel.set_layers((layer,), (layer,))
        renamed = []
        panel.renameRequested.connect(lambda target, name: renamed.append((target, name)))

        with patch.object(QInputDialog, "getText", return_value=("Nieuw", True)):
            panel._request_rename(panel.list.item(0))

        self.assertEqual(renamed, [(layer, "Nieuw")])
        self.assertEqual(layer.name, "Oud")

    def test_blend_mode_reaches_renderer_and_group_seam_is_stable(self):
        layer = self.layer("Blend")
        layer.blend_mode = "overlay"
        layer.parent_group_id = "future-group"
        self.add(layer)
        project = Project()
        project.layers = self.layers
        scene = Scene(CanvasSettings())

        RenderEngine(scene).render(project)

        self.assertEqual(layer.graphics_item.blend_mode, "overlay")
        self.assertEqual(self.layers.children_of("future-group"), (layer,))


if __name__ == "__main__":
    unittest.main()
