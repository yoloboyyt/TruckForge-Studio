import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QImage, QPixmap
from PySide6.QtWidgets import QApplication, QGraphicsPixmapItem, QGraphicsScene

from editor.engine.render_engine import BlendPixmapItem
from editor.layers.layer_factory import LayerFactory
from editor.managers.historymanager import HistoryManager
from editor.tools.colorpickertool import ColorPickerTool
from editor.tools.erasertool import EraserTool
from editor.tools.filltool import FillTool
from editor.tools.painttool import PaintTool


class PaintingEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.history = HistoryManager()
        self.context = SimpleNamespace(
            history=self.history,
            primary_color=QColor("#e8503f"),
            secondary_color=QColor("#396b96"),
            brush_size=8,
            brush_pressure_enabled=True,
        )

    @staticmethod
    def layer(filled=False):
        layer = LayerFactory.blank(64, 64, "Paint")
        if filled:
            layer.pixmap.fill(QColor("#d9a514"))
        scene = QGraphicsScene()
        item = BlendPixmapItem(layer.pixmap, "multiply")
        item.setData(0, layer)
        scene.addItem(item)
        layer.graphics_item = item
        layer.blend_mode = "multiply"
        return layer, scene

    @staticmethod
    def event(point, button=Qt.MouseButton.LeftButton, pressure=None):
        values = {
            "position": lambda: QPointF(point),
            "button": lambda: button,
            "buttons": lambda: button,
        }
        if pressure is not None:
            values["pressure"] = lambda: pressure
        return SimpleNamespace(**values)

    def canvas(self, layer, map_scene=lambda point: QPointF(point)):
        changed = []
        previews = []
        viewport_widget = SimpleNamespace(setCursor=lambda cursor: None, update=lambda: None)
        return SimpleNamespace(
            layer_at=lambda point, include_locked=False: layer,
            select_item=lambda selected: None,
            viewport=SimpleNamespace(
                mapToScene=map_scene, viewport=lambda: viewport_widget,
            ),
            layerChanged=SimpleNamespace(emit=changed.append),
            show_brush_preview=lambda *args: previews.append(args),
            hide_brush_preview=lambda: None,
            changed=changed,
            previews=previews,
        )

    def test_brush_realtime_stroke_is_continuous_and_one_history_entry(self):
        layer, scene = self.layer()
        canvas = self.canvas(layer)
        tool = PaintTool(self.context)
        before = layer.pixmap.copy()

        tool.mouse_press(self.event(QPointF(6, 12)), canvas)
        image_identity = id(tool.image)
        for x in range(7, 55, 3):
            tool.mouse_move(self.event(QPointF(x, 12)), canvas)
            self.assertEqual(id(tool.image), image_identity)
        tool.mouse_release(self.event(QPointF(55, 12)), canvas)

        image = layer.pixmap.toImage()
        self.assertTrue(all(image.pixelColor(x, 12).alpha() > 0 for x in range(6, 56)))
        self.assertEqual(len(self.history.undo_stack), 1)
        self.assertEqual(layer.graphics_item.blend_mode, "multiply")
        self.history.undo()
        self.assertEqual(layer.pixmap.toImage(), before.toImage())
        self.history.redo()
        self.assertTrue(layer.pixmap.toImage().pixelColor(30, 12).alpha() > 0)
        self.assertEqual(canvas.changed, [layer])
        self.assertTrue(canvas.previews)

    def test_eraser_is_atomic_and_creates_clean_transparency(self):
        layer, scene = self.layer(filled=True)
        canvas = self.canvas(layer)
        tool = EraserTool(self.context)

        tool.mouse_press(self.event(QPointF(8, 20)), canvas)
        tool.mouse_move(self.event(QPointF(50, 20)), canvas)
        tool.mouse_release(self.event(QPointF(50, 20)), canvas)

        self.assertEqual(layer.pixmap.toImage().pixelColor(30, 20).alpha(), 0)
        self.assertEqual(len(self.history.undo_stack), 1)
        self.history.undo()
        self.assertEqual(layer.pixmap.toImage().pixelColor(30, 20).alpha(), 255)
        self.history.redo()
        self.assertEqual(layer.pixmap.toImage().pixelColor(30, 20).alpha(), 0)

    def test_escape_cancels_but_tool_switch_commits_active_stroke(self):
        layer, scene = self.layer()
        canvas = self.canvas(layer)
        tool = PaintTool(self.context)
        original = layer.pixmap.copy()

        tool.mouse_press(self.event(QPointF(10, 10)), canvas)
        tool.mouse_move(self.event(QPointF(30, 10)), canvas)
        escape = SimpleNamespace(key=lambda: Qt.Key.Key_Escape)
        self.assertTrue(tool.key_press(escape, canvas))
        self.assertEqual(layer.pixmap.toImage(), original.toImage())
        self.assertFalse(self.history.can_undo())

        tool.mouse_press(self.event(QPointF(10, 20)), canvas)
        tool.mouse_move(self.event(QPointF(30, 20)), canvas)
        tool.deactivate()
        self.assertEqual(len(self.history.undo_stack), 1)

    def test_pressure_contract_and_scene_mapping_are_zoom_independent(self):
        layer, scene = self.layer()
        layer.graphics_item.setScale(2.0)
        scene_point = layer.graphics_item.mapToScene(QPointF(14, 18))
        canvas = self.canvas(layer, map_scene=lambda point: scene_point)
        tool = PaintTool(self.context)
        event = self.event(QPointF(500, 400), pressure=0.25)

        tool.mouse_press(event, canvas)

        self.assertEqual(tool.last_sample.point, QPointF(14, 18))
        self.assertEqual(tool.last_sample.pressure, 0.25)
        tool.mouse_release(event, canvas)
        self.assertTrue(layer.pixmap.toImage().pixelColor(14, 18).alpha() > 0)

    def test_fill_is_pixel_exact_and_one_undoable_action(self):
        layer, scene = self.layer()
        image = layer.pixmap.toImage()
        image.fill(QColor("white"))
        for y in range(image.height()):
            image.setPixelColor(32, y, QColor("black"))
        layer.pixmap = QPixmap.fromImage(image)
        layer.graphics_item.setPixmap(layer.pixmap)
        canvas = self.canvas(layer)

        FillTool(self.context).mouse_press(self.event(QPointF(4, 4)), canvas)

        self.assertEqual(layer.pixmap.toImage().pixelColor(4, 4), self.context.primary_color)
        self.assertEqual(layer.pixmap.toImage().pixelColor(40, 4), QColor("white"))
        self.assertEqual(len(self.history.undo_stack), 1)
        self.history.undo()
        self.assertEqual(layer.pixmap.toImage().pixelColor(4, 4), QColor("white"))

    def test_color_picker_samples_locked_layer_without_history(self):
        layer, scene = self.layer(filled=True)
        layer.locked = True
        include_locked = []
        canvas = self.canvas(layer)

        def pick_layer(point, include_locked=False):
            include_locked_values.append(include_locked)
            return layer

        include_locked_values = include_locked
        canvas.layer_at = pick_layer
        picked = []
        tool = ColorPickerTool(self.context)
        tool.colorPicked.connect(lambda color, secondary: picked.append((color, secondary)))

        tool.mouse_press(self.event(QPointF(2, 2)), canvas)

        self.assertEqual(include_locked, [True])
        self.assertEqual(self.context.primary_color, QColor("#d9a514"))
        self.assertEqual(picked, [(QColor("#d9a514"), False)])
        self.assertFalse(self.history.can_undo())


if __name__ == "__main__":
    unittest.main()
