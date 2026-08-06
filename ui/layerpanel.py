from PySide6.QtCore import QEvent, QItemSelectionModel, QSize, Qt, Signal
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
    QMenu,
    QInputDialog,
)

from ui.icons import IconLibrary
from ui.components import TFPanel, TFTitle, TFLayerItem, TFLayerRow


class LayerPanel(TFPanel):
    """Paint.NET-inspired layer stack with thumbnails and common actions."""

    layerSelected = Signal(object)
    layersSelected = Signal(object)
    visibilityChanged = Signal(object, bool)
    addRequested = Signal()
    deleteRequested = Signal(object)
    duplicateRequested = Signal(object)
    moveUpRequested = Signal(object)
    moveDownRequested = Signal(object)
    lockChanged = Signal(object, bool)
    descriptionChanged = Signal(str)
    renameRequested = Signal(object, str)
    orderRequested = Signal(object)

    def __init__(self):
        super().__init__()
        self._updating = False
        self.icons = IconLibrary("dark")
        self.shortcuts = []
        self.build_ui()

    def build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 10)
        layout.setSpacing(10)

        title = TFTitle("Lagen")
        layout.addWidget(title)

        self.list = QListWidget()
        self.list.setIconSize(QSize(72, 54))
        self.list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.list.setAlternatingRowColors(False)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.list.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.list.setDragDropOverwriteMode(False)
        self.list.setStyleSheet("""
            QListWidget { background: #101215; border: 1px solid #292d33; border-radius: 7px; padding: 5px; outline: 0; }
            QListWidget::item { min-height: 66px; padding: 5px 7px; margin: 2px 0; border: 1px solid transparent; border-radius: 6px; }
            QListWidget::item:hover { background: #20242a; border-color: #343941; }
            QListWidget::item:selected { background: #352d16; color: #f4e3a5; border-color: #7c6724; }
        """)
        self.list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        layout.addWidget(self.list)

        buttons = QHBoxLayout()
        buttons.setSpacing(3)
        self.add_btn = self._button("plus", "Nieuwe laag", "Afbeelding als nieuwe laag toevoegen", "Insert")
        self.delete_btn = self._button("minus", "Laag verwijderen", "Geselecteerde laag verwijderen", "Delete")
        self.duplicate_btn = self._button("duplicate", "Laag dupliceren", "Maak een onafhankelijke kopie van de laag", "Ctrl+D")
        self.up_btn = self._button("up", "Laag omhoog", "Verplaats de laag omhoog in de stapel", "Ctrl+]")
        self.down_btn = self._button("down", "Laag omlaag", "Verplaats de laag omlaag in de stapel", "Ctrl+[")
        for button in (self.add_btn, self.delete_btn, self.duplicate_btn, self.up_btn, self.down_btn):
            buttons.addWidget(button)
        layout.addLayout(buttons)

        self.list.currentItemChanged.connect(self._selection_changed)
        self.list.itemSelectionChanged.connect(self._selections_changed)
        self.list.itemChanged.connect(self._item_changed)
        self.list.customContextMenuRequested.connect(self._show_context_menu)
        self.list.itemDoubleClicked.connect(lambda item: self._request_rename(item))
        self.list.model().rowsMoved.connect(self._rows_moved)
        self.add_btn.clicked.connect(self.addRequested)
        self.delete_btn.clicked.connect(lambda: self._emit_current(self.deleteRequested))
        self.duplicate_btn.clicked.connect(lambda: self._emit_current(self.duplicateRequested))
        self.up_btn.clicked.connect(lambda: self._emit_current(self.moveUpRequested))
        self.down_btn.clicked.connect(lambda: self._emit_current(self.moveDownRequested))
        rename_key = QShortcut(QKeySequence("F2"), self)
        rename_key.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        rename_key.activated.connect(lambda: self._request_rename(self.list.currentItem()))
        self.shortcuts.append(rename_key)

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
        if shortcut not in {"Delete", "Ctrl+D"}:
            key = QShortcut(QKeySequence(shortcut), self)
            key.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            key.activated.connect(button.click)
            self.shortcuts.append(key)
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
        scroll = self.list.verticalScrollBar().value()
        self._updating = True
        self.list.clear()
        for layer in reversed(layers):
            self.add_layer(layer)
        self._updating = False
        if selected:
            selected_layers = selected if isinstance(selected, (tuple, list)) else (selected,)
            self.select_layers(selected_layers)
        self.list.verticalScrollBar().setValue(scroll)

    def add_layer(self, layer):
        state = "Vergrendeld" if layer.locked else "Bewerkbaar"
        item = TFLayerItem()
        item.setData(Qt.ItemDataRole.UserRole, layer)
        pixmap = getattr(layer, "pixmap", None)
        item.setSizeHint(QSize(0, 72))
        if layer.locked:
            item.setToolTip("Vergrendelde laag")
        self.list.addItem(item)
        row = TFLayerRow(
            getattr(layer, "name", "Laag"), pixmap, layer.opacity,
            layer.visible, layer.locked, self.icons, self.list,
            getattr(layer, "blend_mode", "normal"),
        )
        row.visibilityRequested.connect(
            lambda layer=layer: self.visibilityChanged.emit(layer, not layer.visible)
        )
        row.lockRequested.connect(
            lambda layer=layer: self.lockChanged.emit(layer, not layer.locked)
        )
        row.selected.connect(
            lambda modifiers, item=item: self._select_card(item, modifiers)
        )
        self.list.setItemWidget(item, row)

    def _select_card(self, item, modifiers):
        self.list.setFocus(Qt.FocusReason.MouseFocusReason)
        if modifiers & Qt.KeyboardModifier.ControlModifier:
            item.setSelected(not item.isSelected())
            if item.isSelected():
                self.list.setCurrentItem(
                    item, QItemSelectionModel.SelectionFlag.NoUpdate
                )
            return
        if modifiers & Qt.KeyboardModifier.ShiftModifier and self.list.currentItem() is not None:
            anchor = self.list.row(self.list.currentItem())
            target = self.list.row(item)
            self.list.clearSelection()
            for index in range(min(anchor, target), max(anchor, target) + 1):
                self.list.item(index).setSelected(True)
            self.list.setCurrentItem(item, QItemSelectionModel.SelectionFlag.NoUpdate)
            return
        self.list.clearSelection()
        item.setSelected(True)
        self.list.setCurrentItem(item, QItemSelectionModel.SelectionFlag.NoUpdate)

    def _show_context_menu(self, position):
        item = self.list.itemAt(position)
        if item is None:
            return
        layer = item.data(Qt.ItemDataRole.UserRole)
        menu = QMenu(self)
        visibility = menu.addAction("Verbergen" if layer.visible else "Tonen")
        lock = menu.addAction("Ontgrendelen" if layer.locked else "Vergrendelen")
        menu.addSeparator()
        rename = menu.addAction("Hernoemen")
        duplicate = menu.addAction("Dupliceren")
        up = menu.addAction("Omhoog")
        down = menu.addAction("Omlaag")
        menu.addSeparator()
        properties = menu.addAction("Eigenschappen")
        delete = menu.addAction("Verwijderen")
        chosen = menu.exec(self.list.viewport().mapToGlobal(position))
        if chosen is visibility:
            self.visibilityChanged.emit(layer, not layer.visible)
        elif chosen is lock:
            self.lockChanged.emit(layer, not layer.locked)
        elif chosen is rename:
            self._request_rename(item)
        elif chosen is duplicate:
            self.duplicateRequested.emit(layer)
        elif chosen is up:
            self.moveUpRequested.emit(layer)
        elif chosen is down:
            self.moveDownRequested.emit(layer)
        elif chosen is properties:
            self.layerSelected.emit(layer)
        elif chosen is delete:
            self.deleteRequested.emit(layer)

    def _request_rename(self, item):
        if item is None:
            return
        layer = item.data(Qt.ItemDataRole.UserRole)
        name, accepted = QInputDialog.getText(
            self, "Laag hernoemen", "Naam", text=layer.name
        )
        if accepted and name.strip():
            self.renameRequested.emit(layer, name.strip())

    def _rows_moved(self, *args):
        if self._updating:
            return
        visual_order = tuple(
            self.list.item(index).data(Qt.ItemDataRole.UserRole)
            for index in range(self.list.count())
        )
        self.orderRequested.emit(tuple(reversed(visual_order)))

    def clear(self):
        self._updating = True
        self.list.clear()
        self._updating = False

    def current_layer(self):
        item = self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def selected_layers(self):
        return tuple(
            item.data(Qt.ItemDataRole.UserRole) for item in self.list.selectedItems()
        )

    def _selection_changed(self, current, previous):
        if self._updating or current is None:
            return
        self.layerSelected.emit(current.data(Qt.ItemDataRole.UserRole))

    def _selections_changed(self):
        if not self._updating:
            self.layersSelected.emit(self.selected_layers())

    def _item_changed(self, item):
        if self._updating:
            return
        layer = item.data(Qt.ItemDataRole.UserRole)
        self.visibilityChanged.emit(layer, item.checkState() == Qt.CheckState.Checked)

    def select_layer(self, layer):
        self.select_layers((layer,))

    def select_layers(self, layers):
        self._updating = True
        wanted = set(id(layer) for layer in layers)
        current = None
        for index in range(self.list.count()):
            item = self.list.item(index)
            selected = id(item.data(Qt.ItemDataRole.UserRole)) in wanted
            item.setSelected(selected)
            if selected:
                current = item
        if current is not None:
            self.list.setCurrentItem(current, QItemSelectionModel.SelectionFlag.NoUpdate)
        self._updating = False
