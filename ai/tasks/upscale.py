from PySide6.QtCore import Qt
from PySide6.QtGui import QImage


class UpscaleTask:
    def execute(self, image: QImage, factor: int) -> QImage:
        if factor not in (2, 4, 8): raise ValueError("Upscale-factor moet 2, 4 of 8 zijn.")
        return image.scaled(image.width() * factor, image.height() * factor, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
