import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF
from PySide6.QtGui import QColor, QImage, QKeySequence
from PySide6.QtWidgets import QApplication

from app.context import AppContext
from app.services.editor_workflow import EditorWorkflowService
from app.services.vehicle_selection import VehicleSelectionService
from editor.layers.types import LayerType
from ets2.database.repository import TemplateRepository
from ui.aipanel import AIPanel
from ui.mainwindow import MainWindow


class EditorWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self._image("truck.png", 100, 50)
        self._image("trailer.png", 120, 60)
        self._image("logo.png", 20, 10, "#ff0000")
        self._database("truck_database.json", "test.truck", "truck", "truck.png")
        self._database("trailer_database.json", "test.trailer", "trailer", "trailer.png")
        catalog = TemplateRepository(database_dir=self.root)
        self.context = AppContext(project_root=self.root, catalog=catalog)

    def tearDown(self):
        self.temporary.cleanup()

    def _image(self, name, width, height, color="#ffffff"):
        image = QImage(width, height, QImage.Format.Format_ARGB32)
        image.fill(QColor(color))
        self.assertTrue(image.save(str(self.root / name)))

    def _database(self, name, vehicle_id, kind, template):
        record = {
            "id": vehicle_id,
            "kind": kind,
            "name": vehicle_id,
            "game_path": f"vehicle/{kind}/{vehicle_id}",
            "uv_template": template,
            "preview": "",
        }
        (self.root / name).write_text(json.dumps([record]), encoding="utf-8")

    def test_truck_click_creates_ready_project_with_background_and_template(self):
        result = self.context.editor_workflow.select_vehicle("test.truck")

        self.assertIs(self.context.project.current, result.project)
        self.assertEqual(result.project.vehicle_kind, "truck")
        self.assertEqual(result.project.metadata["canvas_size"], [100, 50])
        self.assertEqual(result.project.layers.all(), [result.background, result.template])
        self.assertFalse(result.background.locked)
        self.assertTrue(result.template.locked)
        self.assertEqual(result.template.type, LayerType.TEMPLATE)

    def test_main_window_starts_directly_in_editable_empty_document(self):
        window = MainWindow()
        project = window.context.project.current

        self.assertIs(window.workspace_stack.currentWidget(), window.canvas)
        self.assertIsNotNone(project)
        self.assertEqual(project.layers.count(), 1)
        self.assertEqual(project.metadata["canvas_size"], [1024, 1024])
        layer = project.layers.all()[0]
        self.assertEqual(layer.metadata.get("role"), "paint")
        self.assertIn(layer, window.canvas.selected_layers())
        self.assertFalse(project.modified)
        self.assertLessEqual(window.minimumWidth(), 1280)
        self.assertLessEqual(window.minimumHeight(), 720)
        window.close()

    def test_trailer_click_uses_the_same_direct_workflow(self):
        result = self.context.editor_workflow.select_vehicle("test.trailer")

        self.assertEqual(result.project.vehicle_kind, "trailer")
        self.assertIsNone(result.project.truck)
        self.assertEqual(result.template.width, 120)

    def test_import_centers_and_adds_selected_image_ready_for_ui(self):
        selected = self.context.editor_workflow.select_vehicle("test.truck")
        project, layer = self.context.editor_workflow.import_image(self.root / "logo.png")

        self.assertIs(project, selected.project)
        self.assertTrue(project.layers.contains(layer))
        self.assertEqual(layer.position, QPointF(40, 20))
        self.assertEqual(layer.type, LayerType.IMAGE)

        repeated = self.context.editor_workflow.select_vehicle("test.truck")
        self.assertTrue(repeated.project.layers.contains(layer))

    def test_ai_panel_selects_trailer_and_exposes_ready_controls(self):
        panel = AIPanel(self.context.catalog, ("local",))
        panel.show()
        panel.select_template("test.trailer")
        panel.focus_prompt()
        self.app.processEvents()

        self.assertTrue(panel.trailer_radio.isChecked())
        self.assertEqual(panel.template_box.currentData().id, "test.trailer")
        self.assertTrue(panel.prompt.hasFocus())
        self.assertTrue(panel.generate_button.isEnabled())
        self.assertIsNotNone(panel.preview)
        self.assertIsNotNone(panel.history)
        panel.close()

    def test_asset_click_updates_canvas_layers_properties_and_project(self):
        window = MainWindow()
        window.context.catalog = self.context.catalog
        window.context.vehicle_selection = VehicleSelectionService(
            self.context.catalog, window.context.project, self.root
        )
        window.context.editor_workflow = EditorWorkflowService(
            window.context.project, window.context.vehicle_selection
        )
        window.ai_panel.repository = self.context.catalog
        window.ai_panel.refresh_templates()

        window.select_catalog_vehicle("test.truck")

        project = window.context.project.current
        self.assertEqual(project.vehicle_id, "test.truck")
        self.assertEqual(window.layer_panel.list.count(), 2)
        self.assertEqual(window.property_panel.width.value(), 100)
        self.assertIs(window.canvas.selected_layer(), project.layers.all()[0])
        self.assertGreater(window.canvas.viewport.current_zoom, 0)
        window.close()

    def test_new_layer_button_adds_selects_and_renders_transparent_layer(self):
        window = MainWindow()
        window.context.catalog = self.context.catalog
        window.context.vehicle_selection = VehicleSelectionService(
            self.context.catalog, window.context.project, self.root
        )
        window.context.editor_workflow = EditorWorkflowService(
            window.context.project, window.context.vehicle_selection
        )
        window.select_catalog_vehicle("test.truck")
        before = window.context.project.current.layers.count()

        window.layer_panel.add_btn.click()
        self.app.processEvents()

        project = window.context.project.current
        layer = project.layers.all()[-1]
        self.assertEqual(project.layers.count(), before + 1)
        self.assertEqual(layer.metadata.get("role"), "paint")
        self.assertTrue(layer.pixmap.toImage().pixelColor(0, 0).alpha() == 0)
        self.assertIn(layer, window.canvas.selected_layers())
        self.assertIsNotNone(layer.graphics_item)
        self.assertEqual(window.layer_panel.list.count(), before + 1)
        window.close()

    def test_main_window_clipboard_actions_share_atomic_object_workflow(self):
        window = MainWindow()
        source = window.canvas.selected_layer()
        source.position = QPointF(25, 35)
        source.rotation = 22
        source.opacity = 0.7

        self.assertEqual(window.action_copy.shortcut(), QKeySequence("Ctrl+C"))
        self.assertEqual(window.action_cut.shortcut(), QKeySequence("Ctrl+X"))
        self.assertEqual(window.action_paste.shortcut(), QKeySequence("Ctrl+V"))
        self.assertEqual(window.action_duplicate.shortcut(), QKeySequence("Ctrl+D"))
        self.assertEqual(window.action_delete.shortcut(), QKeySequence("Delete"))

        window.copy_layers()
        window.paste_layers()
        pasted = window.canvas.selected_layer()

        self.assertEqual(window.canvas.project.layers.count(), 2)
        self.assertEqual(pasted.position, QPointF(37, 47))
        self.assertEqual((pasted.rotation, pasted.opacity), (22, 0.7))
        self.assertIsNotNone(pasted.graphics_item)
        self.assertEqual(len(window.context.history.undo_stack), 1)

        window.undo()
        self.assertEqual(window.canvas.project.layers.count(), 1)
        self.assertIs(window.canvas.selected_layer(), source)
        window.redo()
        self.assertEqual(window.canvas.project.layers.count(), 2)
        self.assertIs(window.canvas.selected_layer(), pasted)
        self.assertIsNotNone(pasted.graphics_item)
        window.close()

    def test_new_layer_and_layer_properties_are_atomic_in_main_window(self):
        window = MainWindow()
        self.assertFalse(window.context.history.can_undo())
        before = window.canvas.project.layers.count()

        window.new_layer()
        layer = window.canvas.selected_layer()

        self.assertEqual(window.canvas.project.layers.count(), before + 1)
        self.assertEqual(len(window.context.history.undo_stack), 1)
        window.rename_layer(layer, "Laklaag")
        window.set_layer_opacity(0.4)
        window.set_layer_blend_mode("multiply")
        self.assertEqual((layer.name, layer.opacity, layer.blend_mode), ("Laklaag", 0.4, "multiply"))
        self.assertEqual(len(window.context.history.undo_stack), 4)

        window.undo()
        self.assertEqual(layer.blend_mode, "normal")
        window.undo()
        self.assertEqual(layer.opacity, 1.0)
        window.undo()
        self.assertNotEqual(layer.name, "Laklaag")
        window.undo()
        self.assertEqual(window.canvas.project.layers.count(), before)

        for _ in range(4):
            window.redo()
        self.assertEqual(window.canvas.project.layers.count(), before + 1)
        self.assertEqual((layer.name, layer.opacity, layer.blend_mode), ("Laklaag", 0.4, "multiply"))
        self.assertIsNotNone(layer.graphics_item)
        window.close()


if __name__ == "__main__":
    unittest.main()
