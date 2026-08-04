from PySide6.QtGui import QColor, QImage


class RemoveBackgroundTask:
    """Deterministic chroma-style fallback; AI providers may replace this task."""

    def execute(self, image: QImage, tolerance: int = 24) -> QImage:
        result = image.convertToFormat(QImage.Format.Format_ARGB32)
        background = result.pixelColor(0, 0)
        for y in range(result.height()):
            for x in range(result.width()):
                color = result.pixelColor(x, y)
                distance = abs(color.red()-background.red()) + abs(color.green()-background.green()) + abs(color.blue()-background.blue())
                if distance <= tolerance * 3: color.setAlpha(0); result.setPixelColor(x, y, color)
        return result
