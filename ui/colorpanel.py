from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QColorDialog,
    QGridLayout,
    QHBoxLayout,
    QSlider,
    QSpinBox,
    QVBoxLayout,
)

from ui.components import TFColorChip, TFLabel, TFPanel, TFTitle


class ColorPanel(TFPanel):
    primaryChanged = Signal(QColor)
    secondaryChanged = Signal(QColor)
    brushSizeChanged = Signal(int)

    COLORS = (
        "#111111", "#555b63", "#a8adb3", "#ffffff",
        "#9b2f2f", "#e8503f", "#ed8b2f", "#e6c84f",
        "#4f9b58", "#35bfa2", "#3b91d6", "#475bd1",
        "#754fc2", "#b64ead", "#d04b78", "#8c5a38",
    )

    def __init__(self, primary, secondary, brush_size=12):
        super().__init__()
        self.setObjectName("ColorPanel")
        self.primary, self.secondary = QColor(primary), QColor(secondary)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)
        layout.addWidget(TFTitle("Kleur"))

        active = QHBoxLayout()
        self.primary_button = TFColorChip("Primair")
        self.secondary_button = TFColorChip("Secundair")
        self.primary_button.clicked.connect(lambda: self.choose_color(True))
        self.secondary_button.clicked.connect(lambda: self.choose_color(False))
        active.addWidget(self.primary_button)
        active.addWidget(self.secondary_button)
        layout.addLayout(active)

        palette = QGridLayout()
        palette.setSpacing(4)
        for index, value in enumerate(self.COLORS):
            chip = TFColorChip()
            chip.setFixedSize(24, 20)
            chip.setStyleSheet(
                f"background:{value}; border:1px solid #4b5058; border-radius:4px;"
            )
            chip.setToolTip(value)
            chip.clicked.connect(
                lambda checked=False, color=value: self.set_primary(QColor(color))
            )
            chip.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            chip.customContextMenuRequested.connect(
                lambda pos, color=value: self.set_secondary(QColor(color))
            )
            palette.addWidget(chip, index // 4, index % 4)
        layout.addLayout(palette)

        size_row = QHBoxLayout()
        size_row.addWidget(TFLabel("Penseel", muted=True))
        self.size_slider = QSlider(Qt.Orientation.Horizontal)
        self.size_slider.setRange(1, 200)
        self.size_slider.setValue(brush_size)
        self.size_spin = QSpinBox()
        self.size_spin.setRange(1, 200)
        self.size_spin.setValue(brush_size)
        self.size_spin.setFixedWidth(52)
        self.size_slider.valueChanged.connect(self.size_spin.setValue)
        self.size_spin.valueChanged.connect(self.size_slider.setValue)
        self.size_spin.valueChanged.connect(self.brushSizeChanged)
        size_row.addWidget(self.size_slider, 1)
        size_row.addWidget(self.size_spin)
        layout.addLayout(size_row)
        self._update_buttons()

    def choose_color(self, primary):
        initial = self.primary if primary else self.secondary
        color = QColorDialog.getColor(
            initial, self, "Kleur kiezen", QColorDialog.ColorDialogOption.ShowAlphaChannel
        )
        if color.isValid():
            (self.set_primary if primary else self.set_secondary)(color)

    def set_primary(self, color):
        self.primary = QColor(color)
        self._update_buttons()
        self.primaryChanged.emit(self.primary)

    def set_secondary(self, color):
        self.secondary = QColor(color)
        self._update_buttons()
        self.secondaryChanged.emit(self.secondary)

    def _update_buttons(self):
        self.primary_button.setStyleSheet(
            f"background:{self.primary.name(QColor.NameFormat.HexArgb)}; border:2px solid #d4af37; border-radius:6px;"
        )
        self.secondary_button.setStyleSheet(
            f"background:{self.secondary.name(QColor.NameFormat.HexArgb)}; border:1px solid #6c7179; border-radius:6px;"
        )
