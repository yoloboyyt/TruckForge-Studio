"""Reusable TruckForge UI 2.0 primitives.

Components own visual identity and interaction presentation only. They never know
editor models, managers, projects, or rendering behavior.
"""

from PySide6.QtCore import QSize, Signal, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QComboBox,
    QFrame,
    QGroupBox,
    QLabel,
    QListWidgetItem,
    QToolButton,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout,
    QWidget,
)


class TFPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TFPanel")


class TFCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TFCard")


class TFSection(QGroupBox):
    def __init__(self, title="", parent=None):
        super().__init__(title, parent)
        self.setObjectName("TFSection")


class TFTitle(QLabel):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setObjectName("TFTitle")


class TFLabel(QLabel):
    def __init__(self, text="", parent=None, muted=False):
        super().__init__(text, parent)
        self.setObjectName("TFMutedLabel" if muted else "TFLabel")


class TFNumberBox(QDoubleSpinBox):
    def __init__(self, parent=None, suffix=""):
        super().__init__(parent)
        self.setObjectName("TFNumberBox")
        if suffix:
            self.setSuffix(suffix)


class TFDropdown(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TFDropdown")


class TFIconButton(QToolButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TFIconButton")


class TFToolButton(QToolButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TFToolButton")


class TFToolbar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("TFToolbar")


class TFSeparator(QFrame):
    def __init__(self, orientation="horizontal", parent=None):
        super().__init__(parent)
        self.setObjectName("TFSeparator")
        self.setFrameShape(
            QFrame.Shape.HLine if orientation == "horizontal" else QFrame.Shape.VLine
        )


class TFDocumentTab(TFCard):
    def __init__(self, title="Naamloos.tfs", parent=None):
        super().__init__(parent)
        self.setObjectName("TFDocumentTab")
        self.title = title


class TFLayerItem(QListWidgetItem):
    """Presentation item carrying a layer reference as opaque user data."""


class TFLayerRow(QWidget):
    visibilityRequested = Signal()
    lockRequested = Signal()
    selected = Signal(object)

    def __init__(self, name, preview, opacity, visible, locked, icons, parent=None, blend_mode="normal"):
        super().__init__(parent)
        self.setObjectName("TFLayerRow")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 5, 6, 5)
        layout.setSpacing(8)
        self.visibility_button = TFIconButton()
        self.visibility_button.setIcon(icons.icon("eye" if visible else "eye_off"))
        self.visibility_button.setToolTip("Laag verbergen" if visible else "Laag tonen")
        self.visibility_button.setChecked(visible)
        self.visibility_button.clicked.connect(self.visibilityRequested)
        layout.addWidget(self.visibility_button)

        thumbnail = QLabel()
        thumbnail.setObjectName("TFLayerThumbnail")
        thumbnail.setFixedSize(54, 42)
        thumbnail.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if preview is not None and not preview.isNull():
            thumbnail.setPixmap(preview.scaled(
                50, 38, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        layout.addWidget(thumbnail)

        text = QVBoxLayout()
        text.setSpacing(2)
        name_label = TFLabel(name)
        name_label.setObjectName("TFLayerName")
        blend_label = {
            "normal": "Normaal", "multiply": "Vermenigvuldigen",
            "screen": "Bleken", "overlay": "Bedekken",
        }.get(blend_mode, blend_mode.title())
        meta = TFLabel(f"{blend_label}  ·  {round(opacity * 100)}%", muted=True)
        text.addWidget(name_label)
        text.addWidget(meta)
        layout.addLayout(text, 1)

        self.lock_button = TFIconButton()
        self.lock_button.setIcon(icons.icon("lock" if locked else "unlock"))
        self.lock_button.setToolTip("Ontgrendelen" if locked else "Vergrendelen")
        self.lock_button.clicked.connect(self.lockRequested)
        layout.addWidget(self.lock_button)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.selected.emit(event.modifiers())
            event.accept()
            return
        super().mousePressEvent(event)


class TFStatusChip(QLabel):
    def __init__(self, text="", parent=None, tone="accent"):
        super().__init__(text, parent)
        self.setObjectName("TFStatusChip")
        self.setProperty("tone", tone)


class TFColorChip(QPushButton):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setObjectName("TFColorChip")
