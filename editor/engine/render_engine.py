"""
========================================================
ETS2 AI Skin Studio V3

Render Engine

Version : 3.0.0
========================================================
"""

from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QGraphicsPixmapItem
from time import perf_counter

from editor.layers.types import LayerType
from app.developer_diagnostics import DeveloperDiagnosticsService


BLEND_MODES = {
    "normal": QPainter.CompositionMode.CompositionMode_SourceOver,
    "multiply": QPainter.CompositionMode.CompositionMode_Multiply,
    "screen": QPainter.CompositionMode.CompositionMode_Screen,
    "overlay": QPainter.CompositionMode.CompositionMode_Overlay,
}


class BlendPixmapItem(QGraphicsPixmapItem):
    def __init__(self, pixmap, blend_mode="normal"):
        super().__init__(pixmap)
        self.blend_mode = blend_mode

    def paint(self, painter, option, widget=None):
        painter.save()
        painter.setCompositionMode(BLEND_MODES.get(
            self.blend_mode, QPainter.CompositionMode.CompositionMode_SourceOver
        ))
        super().paint(painter, option, widget)
        painter.restore()


class RenderEngine:

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, scene):

        self.scene = scene

    # =====================================================
    # Public
    # =====================================================

    def render(self, project):
        started = perf_counter()
        self.clear()
        # A project can have been rendered by a previous canvas/scene.  None
        # of those items belong to this freshly rendered scene.
        for layer in project.layers.layers:
            layer.graphics_item = None

        for layer in project.layers.layers:

            self.render_layer(layer)
        DeveloperDiagnosticsService.log(
            "PERFORMANCE", "Renderduur",
            milliseconds=round((perf_counter() - started) * 1000, 2),
            layers=project.layers.count(),
        )

    # =====================================================
    # Layer
    # =====================================================

    def render_layer(self, layer):

        if not layer.visible:
            return

        match layer.type:

            case LayerType.IMAGE:

                self.render_image(layer)

            case LayerType.TEMPLATE:

                self.render_template(layer)

            case LayerType.TEXT:

                self.render_text(layer)

            case LayerType.SHAPE:

                self.render_shape(layer)

            case LayerType.LOGO:

                self.render_logo(layer)

            case LayerType.AI:

                self.render_ai(layer)

            case LayerType.GROUP:

                self.render_group(layer)

    # =====================================================
    # Helpers
    # =====================================================

    def clear(self):
        # QGraphicsScene owns its items.  clear() destroys their C++ objects,
        # so detach every layer first; keeping the Python wrapper on a layer
        # would leave a dangling libshiboken object behind.
        for item in self.scene.items():
            layer = item.data(0)
            if layer is not None and getattr(layer, "graphics_item", None) is item:
                layer.graphics_item = None
        self.scene.clear()
        
    # =====================================================
    # Render Types
    # =====================================================

    def render_image(self, layer):
        self._render_pixmap(layer)

    def render_template(self, layer):
        self._render_pixmap(layer)

    def render_text(self, layer):

        pass

    def render_shape(self, layer):

        pass

    def render_logo(self, layer):
        self._render_pixmap(layer)

    def render_ai(self, layer):
        self._render_pixmap(layer)

    def render_group(self, group):

        for layer in group.children:

            self.render_layer(layer)

    def _render_pixmap(self, layer):
        if layer.pixmap.isNull():
            return
        item = BlendPixmapItem(layer.pixmap, getattr(layer, "blend_mode", "normal"))
        item.setTransformOriginPoint(item.boundingRect().center())
        item.setPos(layer.position)
        item.setRotation(layer.rotation)
        from PySide6.QtGui import QTransform
        item.setTransform(QTransform.fromScale(layer.scale_x, layer.scale_y))
        item.setOpacity(layer.opacity)
        item.setZValue(layer.z_index)
        item.setFlag(QGraphicsPixmapItem.ItemIsSelectable, not layer.locked)
        item.setFlag(QGraphicsPixmapItem.ItemIsMovable, False)
        item.setData(0, layer)
        self.scene.addItem(item)
        layer.graphics_item = item
