from PySide6.QtCore import QEvent, QSize, Qt, Signal
from PySide6.QtGui import QIcon, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from ui.icons import IconLibrary


class LayerPanel(QWidget):
    """Paint.NET-inspired layer stack with thumbnails and common actions."""

    layerSelected = Signal(object)
    visibilityChanged = Signal(object, bool)
    addRequested = Signal()
    deleteRequested = Signal(object)
    duplicateRequested = Signal(object)
    moveUpRequested = Signal(object)
    moveDownRequested = Signal(object)
    descriptionChanged = Signal(str)

    def __init__(self):
        super().__init__()
        self._updating = False
        self.icons = IconLibrary("dark")
        self.shortcuts = []
        self.build_ui()

    def build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        title = QLabel("Lagen")
        title.setStyleSheet("font-size: 15px; font-weight: 600;")
        layout.addWidget(title)

        self.list = QListWidget()
        self.list.setIconSize(QSize(48, 36))
        self.list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.list.setAlternatingRowColors(True)
        self.list.setStyleSheet("""
            QListWidget { background: #252525; border: 1px solid #454545; }
            QListWidget::item { min-height: 44px; padding: 3px; }
            QListWidget::item:selected { background: #167c68; border: 1px solid #25b99a; }
        """)
        layout.addWidget(self.list)

        buttons = QHBoxLayout()
        buttons.setSpacing(3)
        self.add_btn = self._button("plus", "Nieuwe laag", "Afbeelding als nieuwe laag toevoegen", "Insert")
        self.delete_btn = self._button("minus", "Laag verwijderen", "Geselecteerde laag verwijderen", "Delete")
        self.duplicate_btn = self._button("duplicate", "Laag dupliceren", "Maak een onafhankelijke kopie van de laag", "Ctrl+J")
        self.up_btn = self._button("up", "Laag omhoog", "Verplaats de laag omhoog in de stapel", "Ctrl+]")
        self.down_btn = self._button("down", "Laag omlaag", "Verplaats de laag omlaag in de stapel", "Ctrl+[")
        for button in (self.add_btn, self.delete_btn, self.duplicate_btn, self.up_btn, self.down_btn):
            buttons.addWidget(button)
        layout.addLayout(buttons)

        self.list.currentItemChanged.connect(self._selection_changed)
        self.list.itemChanged.connect(self._item_changed)
        self.add_btn.clicked.connect(self.addRequested)
        self.delete_btn.clicked.connect(lambda: self._emit_current(self.deleteRequested))
        self.duplicate_btn.clicked.connect(lambda: self._emit_current(self.duplicateRequested))
        self.up_btn.clicked.connect(lambda: self._emit_current(self.moveUpRequested))
        self.down_btn.clicked.connect(lambda: self._emit_current(self.moveDownRequested))

    def _button(self, icon, label, description, shortcut):
        button = QToolButton()
        button.setIcon(self.icons.icon(icon))
        button.setIconSize(QSize(22, 22))
        button.setFixedSize(34, 30)
        native = QKeySequence(shortcut).toString(QKeySequence.SequenceFormat.NativeText)
        button.setToolTip(f"<b>{label}</b><br>{description}<br><small>Sneltoets: {native}</small>")
        button.setAccessibleName(label); button.setAccessibleDescription(description)
        button.setProperty("description", description)
        button.installEventFilter(self)
        key = QShortcut(QKeySequence(shortcut), self); key.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        key.activated.connect(button.click); self.shortcuts.append(key)
        return button

    def eventFilter(self, watched, event):
        description = watched.property("description") if hasattr(watched, "property") else None
        if description and event.type() == QEvent.Type.Enter:
            self.descriptionChanged.emit(description)
        elif description and event.type() == QEvent.Type.Leave:
            self.descriptionChanged.emit("")
        return super().eventFilter(watched, event)

    def _emit_current(self, signal):
        layer = self.current_layer()
        if layer is not None:
            signal.emit(layer)

    def set_layers(self, layers, selected=None):
        self._updating = True
        self.list.clear()
        for layer in reversed(layers):
            self.add_layer(layer)
        self._updating = False
        if selected is not None:
            self.select_layer(selected)

    def add_layer(self, layer):
        item = QListWidgetItem(getattr(layer, "name", "Laag"))
        item.setData(Qt.ItemDataRole.UserRole, layer)
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Checked if layer.visible else Qt.CheckState.Unchecked)
        pixmap = getattr(layer, "pixmap", None)
        if pixmap is not None and not pixmap.isNull():
            item.setIcon(QIcon(pixmap.scaled(
                48, 36, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )))
        if layer.locked:
            item.setToolTip("Vergrendelde laag")
        self.list.addItem(item)

    def clear(self):
        self._updating = True
        self.list.clear()
        self._updating = False

    def current_layer(self):
        item = self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def _selection_changed(self, current, previous):
        if self._updating or current is None:
            return
        self.layerSelected.emit(current.data(Qt.ItemDataRole.UserRole))

    def _item_changed(self, item):
        if self._updating:
            return
        layer = item.data(Qt.ItemDataRole.UserRole)
        self.visibilityChanged.emit(layer, item.checkState() == Qt.CheckState.Checked)

    def select_layer(self, layer):
        self._updating = True
        for index in range(self.list.count()):
            item = self.list.item(index)
            if item.data(Qt.ItemDataRole.UserRole) is layer:
                self.list.setCurrentItem(item)
                break
        self._updating = False
