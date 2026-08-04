from __future__ import annotations

import random
import time

from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QColor, QFont, QGuiApplication, QImage, QLinearGradient, QPainter, QPen,
)

from ai.providers.base import AIProvider, GenerationRequest, GenerationResult


class LocalPreviewProvider(AIProvider):
    """Deterministic offline generator used for development and tests."""

    name = "local"

    def generate(self, request: GenerationRequest) -> GenerationResult:
        started = time.perf_counter()
        rng = random.Random(request.seed or hash(request.prompt))
        image = QImage(request.width, request.height, QImage.Format.Format_ARGB32)
        gradient = QLinearGradient(0, 0, request.width, request.height)
        gradient.setColorAt(0, QColor.fromHsv(rng.randrange(360), 180, 70))
        gradient.setColorAt(1, QColor.fromHsv(rng.randrange(360), 220, 210))
        painter = QPainter(image)
        painter.fillRect(image.rect(), gradient)
        painter.setPen(QPen(QColor("#d4af37"), 24))
        for offset in range(-request.height, request.width * 2, 180):
            painter.drawLine(offset, request.height, offset + 700, 0)
        if QGuiApplication.instance() is not None:
            painter.setPen(Qt.GlobalColor.white)
            painter.setFont(QFont("Arial", 32, QFont.Weight.Bold))
            painter.drawText(
                image.rect().adjusted(50, 50, -50, -50),
                Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter,
                request.prompt[:120],
            )
        painter.end()
        return GenerationResult(image, self.name, request.model, time.perf_counter() - started)
