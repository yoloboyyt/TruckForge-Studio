from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QColorDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton, QSlider, QSpinBox, QVBoxLayout, QWidget


class ColorPanel(QWidget):
    primaryChanged = Signal(QColor)
    secondaryChanged = Signal(QColor)
    brushSizeChanged = Signal(int)

    COLORS = ["#000000", "#404040", "#808080", "#c0c0c0", "#ffffff", "#7f0000", "#ff0000", "#ff7f00", "#ffff00", "#7fff00", "#00ff00", "#00ff7f", "#00ffff", "#007fff", "#0000ff", "#7f00ff", "#ff00ff", "#ff007f", "#8b4513", "#f5deb3"]

    def __init__(self, primary, secondary, brush_size=12):
        super().__init__()
        self.primary, self.secondary = QColor(primary), QColor(secondary)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        title = QLabel("Kleuren en verven")
        title.setStyleSheet("font-size:15px;font-weight:600;")
        layout.addWidget(title)
        row = QHBoxLayout()
        self.primary_button, self.secondary_button = QPushButton(), QPushButton()
        for button in (self.primary_button, self.secondary_button):
            button.setFixedSize(54, 32); row.addWidget(button)
        row.addStretch(); layout.addLayout(row)
        self.primary_button.setToolTip("Primaire kleur (links)")
        self.secondary_button.setToolTip("Secundaire kleur (rechts)")
        self.primary_button.clicked.connect(lambda: self.choose_color(True))
        self.secondary_button.clicked.connect(lambda: self.choose_color(False))
        grid = QGridLayout(); grid.setSpacing(3)
        for index, value in enumerate(self.COLORS):
            button = QPushButton(); button.setFixedSize(24, 24)
            button.setStyleSheet(f"background:{value};border:1px solid #777;")
            button.setToolTip(f"Links: primair, rechts: secundair ({value})")
            button.clicked.connect(lambda checked=False, color=value: self.set_primary(QColor(color)))
            button.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            button.customContextMenuRequested.connect(lambda pos, color=value: self.set_secondary(QColor(color)))
            grid.addWidget(button, index // 10, index % 10)
        layout.addLayout(grid)
        more = QPushButton("Meer kleuren…"); more.clicked.connect(lambda: self.choose_color(True)); layout.addWidget(more)
        size_row = QHBoxLayout(); size_row.addWidget(QLabel("Penseel:"))
        self.size_slider = QSlider(Qt.Orientation.Horizontal); self.size_slider.setRange(1, 200); self.size_slider.setValue(brush_size)
        self.size_spin = QSpinBox(); self.size_spin.setRange(1, 200); self.size_spin.setValue(brush_size)
        self.size_slider.valueChanged.connect(self.size_spin.setValue); self.size_spin.valueChanged.connect(self.size_slider.setValue); self.size_spin.valueChanged.connect(self.brushSizeChanged)
        size_row.addWidget(self.size_slider, 1); size_row.addWidget(self.size_spin); layout.addLayout(size_row)
        self._update_buttons()

    def choose_color(self, primary):
        initial = self.primary if primary else self.secondary
        color = QColorDialog.getColor(initial, self, "Kleur kiezen", QColorDialog.ColorDialogOption.ShowAlphaChannel)
        if color.isValid(): (self.set_primary if primary else self.set_secondary)(color)

    def set_primary(self, color):
        self.primary = QColor(color); self._update_buttons(); self.primaryChanged.emit(self.primary)

    def set_secondary(self, color):
        self.secondary = QColor(color); self._update_buttons(); self.secondaryChanged.emit(self.secondary)

    def _update_buttons(self):
        self.primary_button.setStyleSheet(f"background:{self.primary.name(QColor.NameFormat.HexArgb)};border:2px solid white;")
        self.secondary_button.setStyleSheet(f"background:{self.secondary.name(QColor.NameFormat.HexArgb)};border:2px solid #888;")
