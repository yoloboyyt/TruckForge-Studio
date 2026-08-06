import os
import math
import unittest
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPixmap
from PySide6.QtWidgets import QApplication, QGraphicsPixmapItem, QGraphicsScene

from editor.layers.background_layer import BackgroundLayer
from editor.core.grid import Grid
from editor.managers.handles_manager import HandleManager
from editor.managers.historymanager import HistoryManager
from editor.managers.selectionmanager import SelectionManager
from editor.managers.toolmanager import ToolManager
from editor.managers.transformmanager import TransformManager, TransformMode
from editor.tools.filltool import FillTool
from editor.tools.movetool import MoveTool
from editor.tools.rotatetool import RotateTool
from editor.tools.scaletool import ScaleTool
from editor.tools.selectiontool import SelectionTool
from editor.core.handles import HandleType
from ui.layerpanel import LayerPanel
from ui.propertypanel import PropertyPanel
from ui.toolbar import MENU_OWNED_SHORTCUTS, TOOLS, ToolBar


class EditorCoreReworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.history = HistoryManager()
        self.transform = TransformManager(self.history)

    @staticmethod
    def layer(x=0, y=0, width=20, height=10):
        layer = BackgroundLayer(width, height)
        layer.position = QPointF(x, y)
        return layer

    @staticmethod
    def attach(scene, layer):
        image = QImage(layer.width, layer.height, QImage.Format.Format_ARGB32)
        image.fill(Qt.GlobalColor.white)
        item = QGraphicsPixmapItem(QPixmap.fromImage(image))
        item.setPos(layer.position)
        item.setData(0, layer)
        scene.addItem(item)
        layer.graphics_item = item
        return item

    def test_selection_tracks_many_layers_and_one_explicit_active_layer(self):
        first, second = self.layer(), self.layer(30, 0)
        selection = SelectionManager()

        selection.set((first, second), active=first)

        self.assertEqual(selection.selection, (second, first))
        self.assertIs(selection.active_layer, first)
        self.assertTrue(first.selected)
        self.assertTrue(second.selected)

    def test_group_move_keeps_models_graphics_and_history_synchronized(self):
        scene = QGraphicsScene()
        first, second = self.layer(10, 20), self.layer(50, 70)
        first_item = self.attach(scene, first)
        second_item = self.attach(scene, second)
        self.assertTrue(self.transform.begin(TransformMode.MOVE, (first, second)))

        self.transform.move(QPointF(15, -5))
        self.transform.commit("Verplaats lagen")

        self.assertEqual(first.position, QPointF(25, 15))
        self.assertEqual(second.position, QPointF(65, 65))
        self.assertEqual(first_item.pos(), first.position)
        self.assertEqual(second_item.pos(), second.position)
        self.assertEqual(len(self.history.undo_stack), 1)
        self.history.undo()
        self.assertEqual(first.position, QPointF(10, 20))
        self.assertEqual(second.position, QPointF(50, 70))
        self.history.redo()
        self.assertEqual(first.position, QPointF(25, 15))
        self.assertEqual(second.position, QPointF(65, 65))

    def test_group_scale_and_rotate_use_one_pipeline(self):
        first, second = self.layer(10, 0), self.layer(30, 0)
        self.transform.begin(TransformMode.SCALE, (first, second), QPointF(0, 0))
        self.transform.scale(2, 3)
        self.transform.commit("Schaal lagen")
        self.assertEqual(first.position, QPointF(30, 10))
        self.assertEqual(second.position, QPointF(70, 10))
        self.assertEqual((first.scale_x, first.scale_y), (2, 3))

        self.transform.begin(TransformMode.ROTATE, (first, second), QPointF(0, 0))
        self.transform.rotate(90)
        self.transform.commit("Draai lagen")
        self.assertAlmostEqual(first.position.x(), -25, places=5)
        self.assertAlmostEqual(first.position.y(), 35, places=5)
        self.assertEqual(first.rotation, 90)
        self.assertEqual(len(self.history.undo_stack), 2)

    def test_rotation_uses_visual_center_and_undo_redo_stay_symmetric(self):
        scene = QGraphicsScene()
        layer = self.layer(10, 20, 20, 10)
        item = self.attach(scene, layer)
        center = QPointF(20, 25)

        self.transform.begin(TransformMode.ROTATE, (layer,), center)
        self.transform.rotate(90)
        self.transform.commit("Draai laag")

        self.assertEqual(layer.position, QPointF(10, 20))
        self.assertEqual(item.transformOriginPoint(), QPointF(10, 5))
        self.assertEqual(item.rotation(), 90)
        after = (QPointF(layer.position), layer.rotation)
        self.history.undo()
        self.assertEqual((layer.position, layer.rotation), (QPointF(10, 20), 0))
        self.history.redo()
        self.assertEqual((layer.position, layer.rotation), after)

    def test_every_resize_handle_changes_only_its_expected_axes(self):
        cases = {
            HandleType.TOP_LEFT: (QPointF(-10, -5), (1.5, 1.5)),
            HandleType.TOP: (QPointF(0, -5), (1.0, 1.5)),
            HandleType.TOP_RIGHT: (QPointF(10, -5), (1.5, 1.5)),
            HandleType.RIGHT: (QPointF(10, 0), (1.5, 1.0)),
            HandleType.BOTTOM_RIGHT: (QPointF(10, 5), (1.5, 1.5)),
            HandleType.BOTTOM: (QPointF(0, 5), (1.0, 1.5)),
            HandleType.BOTTOM_LEFT: (QPointF(-10, 5), (1.5, 1.5)),
            HandleType.LEFT: (QPointF(-10, 0), (1.5, 1.0)),
        }
        for handle_type, (delta, expected) in cases.items():
            with self.subTest(handle=handle_type):
                history = HistoryManager()
                transform = TransformManager(history)
                layer = self.layer(0, 0, 20, 10)
                selection = SelectionManager()
                selection.select(layer)
                handle = SimpleNamespace(
                    handle_type=handle_type,
                    cursor=lambda: Qt.CursorShape.SizeAllCursor,
                )
                viewport_widget = SimpleNamespace(
                    setCursor=lambda cursor: None, update=lambda: None
                )
                canvas = SimpleNamespace(
                    handles=SimpleNamespace(handle_at=lambda pos, cls: handle),
                    selection_bounds=lambda: QRectF(0, 0, 20, 10),
                    viewport=SimpleNamespace(
                        mapToScene=lambda pos: QPointF(pos),
                        viewport=lambda: viewport_widget,
                    ),
                    update_handle_geometry=lambda: None,
                    update_handles=lambda: None,
                )
                context = SimpleNamespace(selection=selection, transform=transform)
                press = SimpleNamespace(position=lambda: QPointF(0, 0))
                move = SimpleNamespace(
                    position=lambda: delta,
                    modifiers=lambda: Qt.KeyboardModifier.NoModifier,
                )
                tool = ScaleTool(context)

                tool.mouse_press(press, canvas)
                tool.mouse_move(move, canvas)

                self.assertAlmostEqual(layer.scale_x, expected[0])
                self.assertAlmostEqual(layer.scale_y, expected[1])
                transform.cancel()

    def test_scale_shift_is_proportional_and_escape_restores_state(self):
        layer = self.layer(0, 0, 20, 10)
        selection = SelectionManager()
        selection.select(layer)
        handle = SimpleNamespace(
            handle_type=HandleType.BOTTOM_RIGHT,
            cursor=lambda: Qt.CursorShape.SizeFDiagCursor,
        )
        viewport_widget = SimpleNamespace(setCursor=lambda cursor: None, update=lambda: None)
        canvas = SimpleNamespace(
            handles=SimpleNamespace(handle_at=lambda pos, cls: handle),
            selection_bounds=lambda: QRectF(0, 0, 20, 10),
            viewport=SimpleNamespace(
                mapToScene=lambda pos: QPointF(pos), viewport=lambda: viewport_widget
            ),
            update_handle_geometry=lambda: None,
            update_handles=lambda: None,
        )
        tool = ScaleTool(SimpleNamespace(selection=selection, transform=self.transform))
        press = SimpleNamespace(position=lambda: QPointF())
        move = SimpleNamespace(
            position=lambda: QPointF(10, 2),
            modifiers=lambda: Qt.KeyboardModifier.ShiftModifier,
        )

        tool.mouse_press(press, canvas)
        tool.mouse_move(move, canvas)
        self.assertEqual((layer.scale_x, layer.scale_y), (1.5, 1.5))
        self.assertTrue(tool.key_press(SimpleNamespace(key=lambda: Qt.Key.Key_Escape), canvas))
        self.assertEqual((layer.scale_x, layer.scale_y), (1.0, 1.0))
        self.assertFalse(self.history.can_undo())

    def test_rotate_shift_enter_escape_and_history_are_symmetric(self):
        layer = self.layer(0, 0, 20, 10)
        selection = SelectionManager()
        selection.select(layer)
        viewport_widget = SimpleNamespace(setCursor=lambda cursor: None, update=lambda: None)
        canvas = SimpleNamespace(
            handles=SimpleNamespace(handle_at=lambda pos, cls: object()),
            selection_bounds=lambda: QRectF(0, 0, 20, 10),
            viewport=SimpleNamespace(
                mapToScene=lambda pos: QPointF(pos), viewport=lambda: viewport_widget
            ),
            update_handle_geometry=lambda: None,
            update_handles=lambda: None,
        )
        tool = RotateTool(SimpleNamespace(selection=selection, transform=self.transform))
        center = QPointF(10, 5)
        press = SimpleNamespace(position=lambda: QPointF(20, 5))
        angle = math.radians(20)
        move = SimpleNamespace(
            position=lambda: center + QPointF(math.cos(angle) * 10, math.sin(angle) * 10),
            modifiers=lambda: Qt.KeyboardModifier.ShiftModifier,
        )

        tool.mouse_press(press, canvas)
        tool.mouse_move(move, canvas)
        self.assertEqual(layer.rotation, 15)
        self.assertTrue(tool.key_press(SimpleNamespace(key=lambda: Qt.Key.Key_Return), canvas))
        self.assertEqual(len(self.history.undo_stack), 1)
        self.history.undo()
        self.assertEqual(layer.rotation, 0)
        self.history.redo()
        self.assertEqual(layer.rotation, 15)

        tool.mouse_press(press, canvas)
        tool.mouse_move(move, canvas)
        self.assertTrue(tool.key_press(SimpleNamespace(key=lambda: Qt.Key.Key_Escape), canvas))
        self.assertEqual(layer.rotation, 15)
        self.assertEqual(len(self.history.undo_stack), 1)

    def test_handle_manager_draws_union_for_multi_selection(self):
        scene = QGraphicsScene()
        first, second = self.layer(0, 0, 20, 10), self.layer(40, 30, 10, 20)
        self.attach(scene, first)
        self.attach(scene, second)
        handles = HandleManager(scene)

        handles.show_for((first, second))

        self.assertEqual(handles.outline.rect().left(), 0)
        self.assertEqual(handles.outline.rect().top(), 0)
        self.assertEqual(handles.outline.rect().right(), 50)
        self.assertEqual(handles.outline.rect().bottom(), 50)
        self.assertEqual(len(handles.handles), 9)

    def test_tool_switch_deactivates_previous_and_cancels_transform(self):
        context = SimpleNamespace(transform=self.transform)
        manager = ToolManager(context)
        previous = manager.current
        layer = self.layer()
        self.transform.begin(TransformMode.MOVE, (layer,))
        self.transform.move(QPointF(5, 5))

        manager.set_tool("paint")

        self.assertFalse(previous.active)
        self.assertTrue(manager.current.active)
        self.assertEqual(manager.current_name, "paint")
        self.assertFalse(self.transform.is_active())
        self.assertEqual(layer.position, QPointF())

    def test_toolbar_matrix_has_icons_and_no_duplicate_file_shortcuts(self):
        toolbar = ToolBar()
        self.assertEqual(set(toolbar.buttons), {spec.name for spec in TOOLS})
        self.assertTrue(all(not button.icon().isNull() for button in toolbar.buttons.values()))
        expected_shortcuts = sum(
            bool(spec.shortcut and spec.name not in MENU_OWNED_SHORTCUTS) for spec in TOOLS
        )
        self.assertEqual(len(toolbar.shortcuts), expected_shortcuts)

    def test_toolbar_makes_the_active_tool_explicit(self):
        toolbar = ToolBar()
        toolbar.button_clicked("move")
        self.assertTrue(toolbar.buttons["move"].isChecked())
        self.assertFalse(toolbar.buttons["selection"].isChecked())
        self.assertIn("Verplaatsen", toolbar.active_tool_label.text())

    def test_fill_is_contiguous_and_undoable(self):
        layer = self.layer(width=8, height=4)
        image = layer.pixmap.toImage()
        image.fill(QColor("white"))
        for y in range(image.height()):
            image.setPixelColor(4, y, QColor("black"))
        layer.pixmap = QPixmap.fromImage(image)
        item = QGraphicsPixmapItem(layer.pixmap)
        layer.graphics_item = item
        context = SimpleNamespace(
            primary_color=QColor("red"), secondary_color=QColor("blue"),
            history=self.history,
        )
        canvas = SimpleNamespace(
            layer_at=lambda position: layer,
            select_item=lambda selected: None,
            viewport=SimpleNamespace(mapToScene=lambda position: QPointF(position)),
            layerChanged=SimpleNamespace(emit=lambda selected: None),
        )
        event = SimpleNamespace(
            position=lambda: QPointF(1, 1),
            button=lambda: Qt.MouseButton.LeftButton,
        )

        FillTool(context).mouse_press(event, canvas)

        self.assertEqual(layer.pixmap.toImage().pixelColor(1, 1), QColor("red"))
        self.assertEqual(layer.pixmap.toImage().pixelColor(6, 1), QColor("white"))
        self.assertEqual(len(self.history.undo_stack), 1)
        self.history.undo()
        self.assertEqual(layer.pixmap.toImage().pixelColor(1, 1), QColor("white"))

    def test_move_tool_preserves_existing_multi_selection(self):
        first, second = self.layer(0, 0), self.layer(30, 10)
        selection = SelectionManager()
        selection.set((first, second), active=first)
        context = SimpleNamespace(
            selection=selection, transform=self.transform, history=self.history
        )
        canvas = SimpleNamespace(
            layer_at=lambda position: first,
            select_item=lambda *args, **kwargs: self.fail("selection was replaced"),
            viewport=SimpleNamespace(
                mapToScene=lambda position: QPointF(position),
                viewport=lambda: SimpleNamespace(
                    update=lambda: None, setCursor=lambda cursor: None
                ),
            ),
            update_handles=lambda: None,
            update_handle_geometry=lambda: None,
            clear_selection=selection.clear,
            snap_move_delta=lambda origin, delta: delta,
        )
        start = SimpleNamespace(
            position=lambda: QPointF(2, 3),
            modifiers=lambda: Qt.KeyboardModifier.NoModifier,
        )
        moved = SimpleNamespace(
            position=lambda: QPointF(12, 8),
            modifiers=lambda: Qt.KeyboardModifier.NoModifier,
        )
        tool = MoveTool(context)

        tool.mouse_press(start, canvas)
        tool.mouse_move(moved, canvas)
        tool.mouse_release(moved, canvas)

        self.assertEqual(first.position, QPointF(10, 5))
        self.assertEqual(second.position, QPointF(40, 15))
        self.assertEqual(selection.selection, (second, first))
        self.assertEqual(len(self.history.undo_stack), 1)

    def test_move_tool_does_not_move_selection_from_empty_canvas(self):
        layer = self.layer(10, 20)
        selection = SelectionManager()
        selection.select(layer)
        context = SimpleNamespace(selection=selection, transform=self.transform)
        canvas = SimpleNamespace(
            layer_at=lambda position: None,
            clear_selection=selection.clear,
        )
        event = SimpleNamespace(
            position=lambda: QPointF(100, 100),
            modifiers=lambda: Qt.KeyboardModifier.NoModifier,
        )

        MoveTool(context).mouse_press(event, canvas)

        self.assertFalse(selection.has_selection)
        self.assertFalse(self.transform.is_active())

    def test_handle_geometry_updates_without_reallocating_items(self):
        scene = QGraphicsScene()
        layer = self.layer(0, 0, 20, 10)
        self.attach(scene, layer)
        handles = HandleManager(scene)
        handles.show_for((layer,))
        identities = tuple(map(id, handles.handles))
        outline_identity = id(handles.outline)
        layer.position = QPointF(30, 40)
        layer.graphics_item.setPos(layer.position)

        handles.update_for((layer,))

        self.assertEqual(tuple(map(id, handles.handles)), identities)
        self.assertEqual(id(handles.outline), outline_identity)
        self.assertEqual(handles.outline.rect().topLeft(), QPointF(30, 40))

    def test_move_shift_constrains_and_escape_cancels_one_transaction(self):
        layer = self.layer(10, 20)
        selection = SelectionManager()
        selection.select(layer)
        viewport_widget = SimpleNamespace(setCursor=lambda cursor: None, update=lambda: None)
        canvas = SimpleNamespace(
            layer_at=lambda position: layer,
            viewport=SimpleNamespace(
                mapToScene=lambda position: QPointF(position),
                viewport=lambda: viewport_widget,
            ),
            snap_move_delta=lambda origin, delta: delta,
            update_handle_geometry=lambda: None,
            update_handles=lambda: None,
            clear_selection=selection.clear,
        )
        press = SimpleNamespace(
            position=lambda: QPointF(0, 0),
            modifiers=lambda: Qt.KeyboardModifier.NoModifier,
        )
        move = SimpleNamespace(
            position=lambda: QPointF(15, 6),
            modifiers=lambda: Qt.KeyboardModifier.ShiftModifier,
        )
        escape = SimpleNamespace(key=lambda: Qt.Key.Key_Escape)
        tool = MoveTool(SimpleNamespace(selection=selection, transform=self.transform))

        tool.mouse_press(press, canvas)
        tool.mouse_move(move, canvas)
        self.assertEqual(layer.position, QPointF(25, 20))
        self.assertTrue(tool.key_press(escape, canvas))

        self.assertEqual(layer.position, QPointF(10, 20))
        self.assertEqual(len(self.history.undo_stack), 0)
        self.assertFalse(self.transform.is_active())

    def test_move_snapping_is_configurable_and_smart_guide_ready(self):
        grid = Grid()
        origin = QPointF(10.25, 10.25)
        delta = QPointF(16.4, 36.8)

        self.assertEqual(grid.snap_delta(origin, delta), QPointF(16.75, 36.75))
        grid.snap_enabled = True
        grid.size = 10
        self.assertEqual(grid.snap_delta(origin, delta), QPointF(19.75, 39.75))
        grid.snap_enabled = False
        grid.pixel_snap_enabled = False
        grid.smart_guides_enabled = True
        snapped = grid.snap_delta(origin, delta, (QPointF(28, 50),))
        self.assertEqual(snapped, QPointF(17.75, 39.75))

    def test_selection_tool_shift_adds_and_control_toggles(self):
        first, second = self.layer(), self.layer(30, 0)
        selection = SelectionManager()
        selection.select(first)
        context = SimpleNamespace(selection=selection)
        picked = [second, first]
        canvas = SimpleNamespace(
            layer_at=lambda position: picked.pop(0),
            select_item=lambda layer, append=False, toggle=False: selection.select(
                layer, append=append, toggle=toggle
            ),
        )
        event = lambda modifiers: SimpleNamespace(
            position=lambda: QPointF(), modifiers=lambda: modifiers
        )
        tool = SelectionTool(context)

        tool.mouse_press(event(Qt.KeyboardModifier.ShiftModifier), canvas)
        self.assertEqual(selection.selection, (first, second))
        tool.mouse_press(event(Qt.KeyboardModifier.ControlModifier), canvas)
        self.assertEqual(selection.selection, (second,))

    def test_selection_tool_marquee_uses_selection_manager_pipeline(self):
        first, second = self.layer(), self.layer(30, 0)
        selection = SelectionManager()
        context = SimpleNamespace(selection=selection)
        boxes = []
        canvas = SimpleNamespace(
            layer_at=lambda position: None,
            viewport=SimpleNamespace(mapToScene=lambda position: QPointF(position)),
            begin_selection_box=lambda start: boxes.append(("begin", start)),
            update_selection_box=lambda rect: boxes.append(("update", rect)),
            end_selection_box=lambda: boxes.append(("end", None)),
            clear_selection=selection.clear,
            layers_in_rect=lambda rect: (first, second),
            select_layers=lambda layers: selection.set(layers),
            select_item=lambda layer, append=False, toggle=False: selection.select(
                layer, append=append, toggle=toggle
            ),
            selected_layers=lambda: selection.selection,
        )
        press = SimpleNamespace(
            position=lambda: QPointF(0, 0),
            modifiers=lambda: Qt.KeyboardModifier.NoModifier,
        )
        release = SimpleNamespace(position=lambda: QPointF(40, 20))
        tool = SelectionTool(context)

        tool.mouse_press(press, canvas)
        tool.mouse_move(release, canvas)
        tool.mouse_release(release, canvas)

        self.assertEqual(selection.selection, (first, second))
        self.assertEqual([entry[0] for entry in boxes], ["begin", "update", "end"])

    def test_selection_tool_deactivation_removes_transient_marquee(self):
        selection = SelectionManager()
        ended = []
        canvas = SimpleNamespace(
            layer_at=lambda position: None,
            viewport=SimpleNamespace(mapToScene=lambda position: QPointF(position)),
            begin_selection_box=lambda start: None,
            end_selection_box=lambda: ended.append(True),
            clear_selection=selection.clear,
        )
        event = SimpleNamespace(
            position=lambda: QPointF(),
            modifiers=lambda: Qt.KeyboardModifier.NoModifier,
        )
        tool = SelectionTool(SimpleNamespace(selection=selection))

        tool.mouse_press(event, canvas)
        tool.deactivate()

        self.assertEqual(ended, [True])

    def test_layer_panel_represents_multi_selection(self):
        first, second = self.layer(), self.layer(30, 0)
        panel = LayerPanel()
        panel.set_layers((first, second), (first, second))

        self.assertEqual(set(map(id, panel.selected_layers())), {id(first), id(second)})

    def test_layer_panel_uses_readable_previews_and_layer_state(self):
        panel = LayerPanel()
        layer = self.layer()
        layer.locked = True
        panel.set_layers((layer,))
        self.assertEqual(panel.list.iconSize().width(), 72)
        row = panel.list.itemWidget(panel.list.item(0))
        self.assertIn("Ontgrendelen", row.lock_button.toolTip())

    def test_property_panel_has_a_contextual_empty_state(self):
        panel = PropertyPanel()
        self.assertTrue(panel.empty_label.isVisibleTo(panel))
        self.assertFalse(panel.transform_group.isVisibleTo(panel))
        panel.set_item(self.layer())
        self.assertFalse(panel.empty_label.isVisibleTo(panel))
        self.assertTrue(panel.transform_group.isVisibleTo(panel))
        panel.set_item(None)
        self.assertTrue(panel.empty_label.isVisibleTo(panel))

    def test_studio_shell_dependency_direction_stays_one_way(self):
        root = Path(__file__).resolve().parents[1]
        shell_source = (root / "ui" / "studio_shell.py").read_text(encoding="utf-8")
        self.assertNotIn("from editor", shell_source)
        self.assertNotIn("from app", shell_source)
        self.assertNotIn("import editor", shell_source)
        self.assertNotIn("import app", shell_source)

        backend_roots = (root / "editor", root / "app")
        for backend_root in backend_roots:
            for source_file in backend_root.rglob("*.py"):
                source = source_file.read_text(encoding="utf-8")
                self.assertNotIn("ui.studio_shell", source, str(source_file))


if __name__ == "__main__":
    unittest.main()
