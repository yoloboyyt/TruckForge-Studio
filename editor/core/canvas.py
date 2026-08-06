"""
========================================================
ETS2 AI Skin Studio V3

Canvas

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QEvent, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QBrush, QPen
from PySide6.QtWidgets import QGraphicsEllipseItem, QGraphicsRectItem, QWidget, QVBoxLayout

from editor.core.scene import Scene
from editor.core.viewport import Viewport
from editor.core.grid import Grid
from editor.managers.handles_manager import HandleManager

from editor.engine.render_engine import RenderEngine
from editor.layers.layer_factory import LayerFactory
from app.developer_diagnostics import DeveloperDiagnosticsService


class Canvas(QWidget):

    layerChanged = Signal(object)

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, context):

        super().__init__()

        self.context = context

        self.scene = Scene(context.canvas_settings)

        self.viewport = Viewport(self.scene)

        self.grid = Grid()

        self.handles = HandleManager(self.scene)

        self.renderer = RenderEngine(self.scene)

        self.project = None

        self._event_tool = None
        self._selection_box = None
        self._brush_preview = None

        self.initialize()

        self.connect_signals()

    # =====================================================
    # Initialize
    # =====================================================

    def initialize(self):

        layout = QVBoxLayout()

        layout.setContentsMargins(0, 0, 0, 0)

        layout.addWidget(self.viewport)

        self.viewport.viewport().installEventFilter(self)

        self.setLayout(layout)

    # =====================================================
    # Signals
    # =====================================================

    def connect_signals(self):

        self.context.project.projectCreated.connect(
            self.set_project
        )

        self.context.project.projectOpened.connect(
            self.set_project
        )

        self.context.selection.selectionChanged.connect(
            self.update_handles
        )

        self.context.tools.toolChanged.connect(self._tool_changed)

    # =====================================================
    # Project
    # =====================================================

    def set_project(self, project):
        if project is not self.project:
            # A selection belongs to the old scene/project and must not be
            # consulted after its graphics items are destroyed.
            self.clear_selection()
        self.project = project

        self.refresh()

    def refresh(self):

        if self.project is None:
            DeveloperDiagnosticsService.log("WARNINGS", "Refresh zonder project")
            return

        DeveloperDiagnosticsService.log("CANVAS", "Refresh()", layers=self.project.layers.count())
        width, height = self.project.metadata.get("canvas_size", (0, 0))
        self.scene.set_canvas_rect(QRectF(0, 0, width, height))
        self.end_selection_box()
        self.hide_brush_preview()
        self.handles.clear()
        self.renderer.render(self.project)
        self.update_handles()

    # =====================================================
    # Selection
    # =====================================================

    def selected_layer(self):
        return self.context.selection.current

    def selected_layers(self):
        return self.context.selection.selection

    def active_layer(self):
        return self.context.selection.active_layer

    def clear_selection(self):
        had_selection = self.context.selection.has_selection
        self.context.selection.clear()
        if not had_selection:
            self.scene.clearSelection()
            self.handles.clear()

    # =====================================================
    # Zoom
    # =====================================================

    def zoom_in(self):
        DeveloperDiagnosticsService.log("CANVAS", "Zoom", direction="in")
        self.viewport.zoom_in()

    def zoom_out(self):
        DeveloperDiagnosticsService.log("CANVAS", "Zoom", direction="out")
        self.viewport.zoom_out()

    def reset_zoom(self):
        DeveloperDiagnosticsService.log("CANVAS", "Zoom", direction="reset")
        self.viewport.reset_zoom()

    def fit_project(self):
        if self.project is None:
            return
        width, height = self.project.metadata.get("canvas_size", (0, 0))
        if width and height:
            self.viewport.fit_canvas(QRectF(0, 0, width, height))

    # =====================================================
    # Grid
    # =====================================================

    def show_grid(self):

        self.grid.enabled = True

        self.viewport.viewport().update()

    def hide_grid(self):

        self.grid.enabled = False

        self.viewport.viewport().update()

    def toggle_grid(self):

        self.grid.enabled = not self.grid.enabled

        self.viewport.viewport().update()

    def configure_snapping(self, *, grid=None, pixels=None, smart_guides=None, size=None):
        """Configure move snapping without coupling tools to UI controls."""
        if grid is not None:
            self.grid.snap_enabled = bool(grid)
        if pixels is not None:
            self.grid.pixel_snap_enabled = bool(pixels)
        if smart_guides is not None:
            self.grid.smart_guides_enabled = bool(smart_guides)
        if size is not None:
            self.grid.size = max(1, int(size))

    def snap_move_delta(self, origin, delta, guide_points=()):
        return self.grid.snap_delta(origin, delta, guide_points)

    # =====================================================
    # Layer
    # =====================================================

    def add_layer(self, layer):
        if self.project is None:
            self.set_project(self.context.project.create())
        self.project.layers.add(layer)
        DeveloperDiagnosticsService.log("LAYERS", "Layer toegevoegd", layer=layer.name)

        self.refresh()

    def remove_layer(self, layer):
        if self.context.selection.is_selected(layer):
            self.context.selection.remove(layer)
        self.project.layers.remove(layer)
        DeveloperDiagnosticsService.log("LAYERS", "Layer verwijderd", layer=layer.name)

        self.refresh()

    def clear(self):
        if self.project is None:
            return
        self.project.layers.clear()

        self.refresh()

    def clear_scene(self):
        self.clear_selection()
        self.end_selection_box()
        self.hide_brush_preview()
        self.handles.clear()
        self.renderer.clear()
        if self.project is not None:
            self.project.layers.clear()

    def load_image(self, filename):
        layer = LayerFactory.image(filename)
        if not layer.is_valid:
            DeveloperDiagnosticsService.log("WARNINGS", "Bestand niet gevonden of ongeldige afbeelding", path=str(filename))
            raise ValueError(f"Afbeelding kan niet worden geladen: {filename}")
        DeveloperDiagnosticsService.log("ASSETS", "PNG geladen", path=str(filename))
        self.add_layer(layer)
        return layer

    def load_template(self, truck):
        filename = getattr(truck, "uv_template", None)
        if not filename:
            DeveloperDiagnosticsService.log("WARNINGS", "Template ontbreekt")
            return False
        layer = LayerFactory.template(filename)
        if not layer.is_valid:
            DeveloperDiagnosticsService.log("WARNINGS", "Template niet gevonden", path=str(filename))
            return False
        DeveloperDiagnosticsService.log("ASSETS", "Template geladen", path=str(filename))
        self.add_layer(layer)
        return True

    def selected_item(self):
        return self.selected_layer()

    def select_item(self, layer, append=False, toggle=False):
        if self.project is None or not self.project.layers.contains(layer):
            return
        self.context.selection.select(layer, append=append, toggle=toggle)

    def select_layers(self, layers, active=None):
        valid = tuple(
            layer for layer in layers
            if self.project is not None and self.project.layers.contains(layer)
        )
        self.context.selection.set(valid, active)

    def update_handles(self):
        DeveloperDiagnosticsService.log("CANVAS", "Update Handles()")
        self.scene.clearSelection()
        if self.context.tools.current_name not in {"selection", "move"}:
            self.handles.clear()
            return
        for layer in self.context.selection.selection:
            item = layer.graphics_item
            if self.handles.is_usable(item):
                item.setSelected(True)
        self.handles.show_for(self.context.selection.selection)

    def update_handle_geometry(self):
        self.handles.update_for(self.context.selection.selection)

    def _tool_changed(self, name, tool):
        self.hide_brush_preview()
        self.viewport.viewport().setCursor(tool.cursor)
        self._event_tool = None
        self.update_handles()

    def layer_at(self, viewport_position, include_locked=False):
        scene_position = self.viewport.mapToScene(viewport_position)
        for item in self.scene.items(scene_position):
            layer = item.data(0)
            if layer is not None and (include_locked or not layer.locked):
                return layer
        return None

    def selection_bounds(self):
        rect = None
        for layer in self.context.selection.editable:
            item = layer.graphics_item
            if not self.handles.is_usable(item):
                continue
            bounds = item.sceneBoundingRect()
            rect = bounds if rect is None else rect.united(bounds)
        return rect

    def layers_in_rect(self, rect):
        """Return editable layers intersecting a scene-space marquee, in stack order."""
        if self.project is None or rect.isEmpty():
            return ()
        matches = []
        for layer in self.project.layers.all():
            item = layer.graphics_item
            if layer.locked or not self.handles.is_usable(item):
                continue
            if item.sceneBoundingRect().intersects(rect):
                matches.append(layer)
        return tuple(matches)

    def begin_selection_box(self, start):
        self.end_selection_box()
        pen = QPen(QColor("#D9A514"), 1, Qt.PenStyle.DashLine)
        pen.setCosmetic(True)
        box = QGraphicsRectItem(QRectF(start, start))
        box.setPen(pen)
        box.setBrush(QColor(217, 165, 20, 28))
        box.setZValue(1_000_000)
        self.scene.addItem(box)
        self._selection_box = box

    def update_selection_box(self, rect):
        if self._selection_box is not None and self._selection_box.scene() is self.scene:
            self._selection_box.setRect(rect)

    def end_selection_box(self):
        box = self._selection_box
        self._selection_box = None
        if box is not None and box.scene() is self.scene:
            self.scene.removeItem(box)

    def show_brush_preview(self, layer, local_point, diameter, erasing=False):
        item = layer.graphics_item
        if not self.handles.is_usable(item):
            self.hide_brush_preview()
            return
        half = max(0.5, float(diameter) / 2)
        local_rect = QRectF(
            local_point.x() - half, local_point.y() - half,
            half * 2, half * 2,
        )
        scene_rect = item.mapRectToScene(local_rect).boundingRect()
        if self._brush_preview is None or self._brush_preview.scene() is not self.scene:
            preview = QGraphicsEllipseItem()
            pen = QPen(QColor("#ffffff"), 1)
            pen.setCosmetic(True)
            preview.setPen(pen)
            preview.setBrush(QBrush(
                QColor(220, 70, 70, 35) if erasing else QColor(255, 255, 255, 25)
            ))
            preview.setZValue(1_000_001)
            self.scene.addItem(preview)
            self._brush_preview = preview
        self._brush_preview.setRect(scene_rect)
        self._brush_preview.setVisible(True)

    def hide_brush_preview(self):
        preview = self._brush_preview
        self._brush_preview = None
        if preview is not None and preview.scene() is self.scene:
            self.scene.removeItem(preview)

    @property
    def tools(self):
        return self.context.tools

    @property
    def selection_manager(self):
        return self.context.selection

    # =====================================================
    # Helpers
    # =====================================================

    @property
    def has_project(self):

        return self.project is not None

    @property
    def layer_count(self):

        if not self.project:

            return 0

        return self.project.layers.count()

    @property
    def scene_items(self):

        return self.scene.item_count

    def eventFilter(self, watched, event):
        if watched is self.viewport.viewport() and self.context.tools.current:
            if event.type() == QEvent.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.MiddleButton:
                    return super().eventFilter(watched, event)
                scene_position = self.viewport.mapToScene(event.position().toPoint())
                from editor.core.handles import ResizeHandle, RotateHandle
                if self.handles.handle_at(scene_position, ResizeHandle):
                    self._event_tool = self.context.tools.tools["scale"]
                elif self.handles.handle_at(scene_position, RotateHandle):
                    self._event_tool = self.context.tools.tools["rotate"]
                else:
                    self._event_tool = self.context.tools.current
                self._event_tool.mouse_press(event, self)
                return True
            elif event.type() == QEvent.Type.MouseMove:
                if self._event_tool:
                    self._event_tool.mouse_move(event, self)
                    return True
                self.context.tools.current.hover_move(event, self)
            elif event.type() == QEvent.Type.Leave:
                self.context.tools.current.hover_leave(self)
            elif event.type() == QEvent.Type.MouseButtonRelease:
                if event.button() == Qt.MouseButton.MiddleButton:
                    return super().eventFilter(watched, event)
                if self._event_tool:
                    self._event_tool.mouse_release(event, self)
                self._event_tool = None
                return True
            elif event.type() == QEvent.Type.KeyPress:
                return bool(self.context.tools.current.key_press(event, self))
            elif event.type() == QEvent.Type.KeyRelease:
                return bool(self.context.tools.current.key_release(event, self))
        return super().eventFilter(watched, event)
