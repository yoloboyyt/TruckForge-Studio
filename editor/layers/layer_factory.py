from editor.layers.image_layer import ImageLayer
from editor.layers.template_layer import TemplateLayer
from editor.layers.text_layer import TextLayer
from editor.layers.shape_layer import ShapeLayer
from editor.layers.logo_layer import LogoLayer
from editor.layers.ai_layer import AILayer


class LayerFactory:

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
