from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF


@dataclass(frozen=True, slots=True)
class IconPalette:
    normal: QColor
    hover: QColor
    active: QColor
    disabled: QColor


class IconLibrary:
    """Single scalable line-icon library for every editor action and state."""

    PALETTES = {
        "dark": IconPalette(QColor("#d7d7d7"), QColor("#ffffff"), QColor("#d4af37"), QColor("#686868")),
        "light": IconPalette(QColor("#343434"), QColor("#000000"), QColor("#9a7414"), QColor("#aaaaaa")),
    }

    def __init__(self, theme: str = "dark", size: int = 24):
        self.theme = theme
        self.size = size

    def icon(self, name: str) -> QIcon:
        palette = self.PALETTES[self.theme]
        icon = QIcon()
        icon.addPixmap(self._pixmap(name, palette.normal), QIcon.Mode.Normal, QIcon.State.Off)
        icon.addPixmap(self._pixmap(name, palette.hover), QIcon.Mode.Active, QIcon.State.Off)
        icon.addPixmap(self._pixmap(name, palette.active), QIcon.Mode.Normal, QIcon.State.On)
        icon.addPixmap(self._pixmap(name, palette.active), QIcon.Mode.Active, QIcon.State.On)
        icon.addPixmap(self._pixmap(name, palette.disabled), QIcon.Mode.Disabled, QIcon.State.Off)
        return icon

    def _pixmap(self, name: str, color: QColor) -> QPixmap:
        pixmap = QPixmap(self.size, self.size); pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap); painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(color, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen); painter.setBrush(Qt.BrushStyle.NoBrush)
        getattr(self, f"_draw_{name}")(painter)
        painter.end(); return pixmap

    @staticmethod
    def _draw_folder(p):
        path = QPainterPath(); path.moveTo(3, 7); path.lineTo(9, 7); path.lineTo(11, 10); path.lineTo(21, 10); path.lineTo(19, 20); path.lineTo(3, 20); path.closeSubpath(); p.drawPath(path); p.drawLine(3, 7, 3, 20)
    @staticmethod
    def _draw_cursor(p):
        path=QPainterPath(); path.moveTo(5,3); path.lineTo(18,14); path.lineTo(12,15); path.lineTo(9,21); path.closeSubpath(); p.drawPath(path)
    @staticmethod
    def _draw_move(p):
        p.drawLine(12,3,12,21); p.drawLine(3,12,21,12)
        p.drawLine(12,3,9,6); p.drawLine(12,3,15,6)
        p.drawLine(12,21,9,18); p.drawLine(12,21,15,18)
        p.drawLine(3,12,6,9); p.drawLine(3,12,6,15)
        p.drawLine(21,12,18,9); p.drawLine(21,12,18,15)
    @staticmethod
    def _draw_scale(p):
        p.drawRect(QRectF(5,5,14,14)); p.drawRect(QRectF(3,3,4,4)); p.drawRect(QRectF(17,17,4,4)); p.drawLine(9,15,15,9); p.drawLine(12,9,15,9); p.drawLine(15,9,15,12)
    @staticmethod
    def _draw_rotate(p):
        p.drawArc(QRectF(4,4,16,16),35*16,285*16); p.drawLine(18,4,21,8); p.drawLine(18,4,14,5)
    @staticmethod
    def _draw_brush(p):
        p.drawLine(6,18,17,5); p.drawLine(9,20,20,7); p.drawLine(17,5,20,7); path=QPainterPath(); path.moveTo(6,18); path.cubicTo(3,18,4,22,9,20); p.drawPath(path)
    @staticmethod
    def _draw_fill(p):
        poly=QPolygonF([QPointF(5,11),QPointF(12,4),QPointF(19,11),QPointF(12,18)]); p.drawPolygon(poly); p.drawLine(5,20,19,20); p.drawEllipse(QPointF(19,16),1.5,2)
    @staticmethod
    def _draw_eraser(p):
        poly=QPolygonF([QPointF(5,15),QPointF(13,6),QPointF(20,13),QPointF(12,21)]); p.drawPolygon(poly); p.drawLine(8,12,15,18)
    @staticmethod
    def _draw_eyedropper(p):
        p.drawLine(6, 19, 17, 8); p.drawLine(9, 22, 20, 11)
        p.drawLine(17, 8, 20, 11); p.drawLine(14, 5, 21, 12)
        p.drawLine(5, 20, 9, 20); p.drawLine(5, 20, 5, 16)
    @staticmethod
    def _draw_open(p):
        IconLibrary._draw_folder(p); p.drawLine(12,13,12,18); p.drawLine(9,16,12,19); p.drawLine(15,16,12,19)
    @staticmethod
    def _draw_save(p):
        p.drawRect(QRectF(4,3,16,18)); p.drawRect(QRectF(7,3,9,6)); p.drawRect(QRectF(7,14,10,7)); p.drawLine(14,4,14,8)
    @staticmethod
    def _draw_robot(p):
        p.drawRoundedRect(QRectF(4,7,16,13),3,3); p.drawLine(12,7,12,4); p.drawEllipse(QPointF(12,3),1,1); p.drawEllipse(QPointF(9,13),1,1); p.drawEllipse(QPointF(15,13),1,1); p.drawLine(9,17,15,17)
    @staticmethod
    def _draw_plus(p):
        p.drawLine(12,5,12,19); p.drawLine(5,12,19,12)
    @staticmethod
    def _draw_minus(p):
        p.drawLine(5,12,19,12)
    @staticmethod
    def _draw_duplicate(p):
        p.drawRect(QRectF(7,7,12,12)); p.drawRect(QRectF(4,4,12,12))
    @staticmethod
    def _draw_up(p):
        p.drawLine(12,19,12,5); p.drawLine(12,5,6,11); p.drawLine(12,5,18,11)
    @staticmethod
    def _draw_down(p):
        p.drawLine(12,5,12,19); p.drawLine(12,19,6,13); p.drawLine(12,19,18,13)
    @staticmethod
    def _draw_eye(p):
        path=QPainterPath(); path.moveTo(3,12); path.cubicTo(7,5,17,5,21,12); path.cubicTo(17,19,7,19,3,12); p.drawPath(path); p.drawEllipse(QPointF(12,12),3,3)
    @staticmethod
    def _draw_eye_off(p):
        IconLibrary._draw_eye(p); p.drawLine(4,4,20,20)
    @staticmethod
    def _draw_lock(p):
        p.drawRoundedRect(QRectF(5,10,14,11),2,2); p.drawArc(QRectF(8,3,8,12),0,180*16); p.drawLine(12,14,12,18)
    @staticmethod
    def _draw_unlock(p):
        p.drawRoundedRect(QRectF(5,10,14,11),2,2); p.drawArc(QRectF(11,3,8,12),0,150*16); p.drawLine(12,14,12,18)
