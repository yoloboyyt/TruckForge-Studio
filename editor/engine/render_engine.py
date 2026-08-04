"""
========================================================
ETS2 AI Skin Studio V3

Render Engine

Version : 3.0.0
========================================================
"""

from PySide6.QtWidgets import QGraphicsPixmapItem

from editor.layers.types import LayerType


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
        for layer in project.layers.layers:
            layer.graphics_item = None
        self.clear()

        for layer in project.layers.layers:

            self.render_layer(layer)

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
        item = QGraphicsPixmapItem(layer.pixmap)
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
