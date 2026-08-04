"""
========================================================
ETS2 AI Skin Studio V3

Canvas

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QEvent, QRectF, Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout

from editor.core.scene import Scene
from editor.core.viewport import Viewport
from editor.core.grid import Grid
from editor.managers.handles_manager import HandleManager

from editor.engine.render_engine import RenderEngine
from editor.layers.layer_factory import LayerFactory


class Canvas(QWidget):

    layerChanged = Signal(object)

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, context):

        super().__init__()

        self.context = context

        self.scene = Scene()

        self.viewport = Viewport(self.scene)

        self.grid = Grid()

        self.handles = HandleManager(self.scene)

        self.renderer = RenderEngine(self.scene)

        self.project = None

        self._event_tool = None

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

    # =====================================================
    # Project
    # =====================================================

    def set_project(self, project):

        self.project = project

        self.refresh()

    def refresh(self):

        if self.project is None:
            return

        self.handles.clear()
        self.renderer.render(self.project)
        self.update_handles()

    # =====================================================
    # Selection
    # =====================================================

    def selected_layer(self):
        return self.context.selection.current

    def clear_selection(self):

        self.context.selection.clear()
        self.scene.clearSelection()
        self.handles.clear()

    # =====================================================
    # Zoom
    # =====================================================

    def zoom_in(self):

        self.viewport.zoom_in()

    def zoom_out(self):

        self.viewport.zoom_out()

    def reset_zoom(self):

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

    # =====================================================
    # Layer
    # =====================================================

    def add_layer(self, layer):
        if self.project is None:
            self.set_project(self.context.project.create())
        self.project.layers.add(layer)

        self.refresh()

    def remove_layer(self, layer):
        if self.context.selection.is_selected(layer):
            self.context.selection.remove(layer)
        self.project.layers.remove(layer)

        self.refresh()

    def clear(self):
        if self.project is None:
            return
        self.project.layers.clear()

        self.refresh()

    def clear_scene(self):
        self.scene.clear()
        if self.project is not None:
            self.project.layers.clear()

    def load_image(self, filename):
        layer = LayerFactory.image(filename)
        if not layer.is_valid:
            raise ValueError(f"Afbeelding kan niet worden geladen: {filename}")
        self.add_layer(layer)
        return layer

    def load_template(self, truck):
        filename = getattr(truck, "uv_template", None)
        if not filename:
            return False
        layer = LayerFactory.template(filename)
        if not layer.is_valid:
            return False
        self.add_layer(layer)
        return True

    def selected_item(self):
        return self.selected_layer()

    def select_item(self, layer, append=False):
        if self.project is None or not self.project.layers.contains(layer):
            return
        if append:
            self.context.selection.add(layer)
        else:
            self.context.selection.select(layer)
        if layer.graphics_item:
            layer.graphics_item.setSelected(True)
        self.update_handles()

    def update_handles(self):
        self.handles.show_for(self.selected_layer())

    def layer_at(self, viewport_position):
        scene_position = self.viewport.mapToScene(viewport_position)
        for item in self.scene.items(scene_position):
            layer = item.data(0)
            if layer is not None and not layer.locked:
                return layer
        return None

    @property
    def tools(self):
        return self.context.tools

    @property
    def selection_manager(self):
        return self.context.selection

    # =====================================================
    # Mouse
    # =====================================================

    def mousePressEvent(self, event):

        if self.context.tools.current:

            self.context.tools.current.mouse_press(
                event,
                self,
            )

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):

        if self.context.tools.current:

            self.context.tools.current.mouse_move(
                event,
                self,
            )

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):

        if self.context.tools.current:

            self.context.tools.current.mouse_release(
                event,
                self,
            )

        super().mouseReleaseEvent(event)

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
                scene_position = self.viewport.mapToScene(event.position().toPoint())
                from editor.core.handles import ResizeHandle, RotateHandle
                if self.handles.handle_at(scene_position, ResizeHandle):
                    self._event_tool = self.context.tools.tools["scale"]
                elif self.handles.handle_at(scene_position, RotateHandle):
                    self._event_tool = self.context.tools.tools["rotate"]
                else:
                    self._event_tool = self.context.tools.current
                self._event_tool.mouse_press(event, self)
            elif event.type() == QEvent.Type.MouseMove:
                if self._event_tool:
                    self._event_tool.mouse_move(event, self)
            elif event.type() == QEvent.Type.MouseButtonRelease:
                if self._event_tool:
                    self._event_tool.mouse_release(event, self)
                self._event_tool = None
        return super().eventFilter(watched, event)
