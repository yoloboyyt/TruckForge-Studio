from editor.layers.image_layer import ImageLayer
from editor.layers.types import LayerType


class LogoLayer(ImageLayer):
    def __init__(self, filename: str):
        super().__init__(filename)
        self.type = LayerType.LOGO
        self.name = f"Logo - {self.name}"
