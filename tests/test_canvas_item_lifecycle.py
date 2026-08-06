import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QApplication, QGraphicsPixmapItem, QGraphicsScene
from shiboken6 import isValid

from editor.engine.render_engine import RenderEngine
from editor.managers.handles_manager import HandleManager


class CanvasItemLifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def make_layer_and_item(self, scene):
        pixmap = QPixmap.fromImage(QImage(10, 10, QImage.Format.Format_ARGB32))
        item = QGraphicsPixmapItem(pixmap)
        layer = SimpleNamespace(
            graphics_item=item,
            visible=True,
            locked=False,
        )
        item.setData(0, layer)
        scene.addItem(item)
        return layer, item

    def test_renderer_detaches_layer_before_scene_clear_deletes_item(self):
        scene = QGraphicsScene()
        renderer = RenderEngine(scene)
        layer, item = self.make_layer_and_item(scene)

        renderer.clear()

        self.assertIsNone(layer.graphics_item)
        self.assertFalse(isValid(item))

    def test_handles_ignore_and_detach_item_deleted_by_external_scene_clear(self):
        scene = QGraphicsScene()
        manager = HandleManager(scene)
        layer, item = self.make_layer_and_item(scene)
        manager.show_for(layer)

        scene.clear()
        self.assertFalse(isValid(item))

        manager.show_for(layer)

        self.assertIsNone(layer.graphics_item)
        self.assertEqual(manager.handles, [])

    def test_handles_reject_item_removed_from_scene(self):
        scene = QGraphicsScene()
        manager = HandleManager(scene)
        layer, item = self.make_layer_and_item(scene)
        scene.removeItem(item)

        manager.show_for(layer)

        self.assertIsNone(layer.graphics_item)
        self.assertTrue(isValid(item))


if __name__ == "__main__":
    unittest.main()
