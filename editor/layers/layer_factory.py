from editor.layers.image_layer import ImageLayer
from editor.layers.template_layer import TemplateLayer
from editor.layers.text_layer import TextLayer
from editor.layers.shape_layer import ShapeLayer
from editor.layers.logo_layer import LogoLayer
from editor.layers.ai_layer import AILayer
from editor.layers.raster_layer import RasterLayer


class LayerFactory:

    @staticmethod
    def blank(width, height, name="Nieuwe laag"):
        return RasterLayer(width, height, name)

    @staticmethod
    def clone(layer):
        """Create a detached independent layer snapshot for object workflows."""
        clone = copy.copy(layer)
        clone.id = str(uuid4())
        clone.selected = False
        clone.graphics_item = None
        clone.metadata = copy.deepcopy(layer.metadata)
        pixmap = getattr(layer, "pixmap", None)
        if pixmap is not None:
            clone.pixmap = QPixmap(pixmap.copy())
        thumbnail = getattr(layer, "thumbnail", None)
        if isinstance(thumbnail, QPixmap):
            clone.thumbnail = QPixmap(thumbnail.copy())
        return clone

    # =====================================================
    # Image
    # =====================================================

    @staticmethod
    def image(filename):

        return ImageLayer(filename)

    # =====================================================
    # Template
    # =====================================================

    @staticmethod
    def template(filename):

        return TemplateLayer(filename)

    # =====================================================
    # Text
    # =====================================================

    @staticmethod
    def text(text="Text"):

        return TextLayer(text)

    # =====================================================
    # Shape
    # =====================================================

    @staticmethod
    def shape():

        return ShapeLayer()

    # =====================================================
    # Guide
    # =====================================================

    @staticmethod
    def guide():
        raise NotImplementedError("Guide layers are not implemented yet")

    # =====================================================
    # Logo
    # =====================================================

    @staticmethod
    def logo(filename):
        return LogoLayer(filename)

    # =====================================================
    # AI
    # =====================================================

    @staticmethod
    def ai(image, metadata):
        return AILayer(image, metadata)
import copy
from uuid import uuid4

from PySide6.QtGui import QPixmap
