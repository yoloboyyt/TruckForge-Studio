from collections import OrderedDict

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QComboBox, QLabel, QListWidget, QListWidgetItem, QVBoxLayout, QWidget

from ets2.database.repository import TemplateRepository


class AssetBrowser(QWidget):
    """Lazy asset list with a bounded preview cache."""

    vehicleActivated = Signal(str)
    CACHE_LIMIT = 24

    def __init__(self, catalog: TemplateRepository):
        super().__init__()
        self.catalog = catalog
        self._loaded = False
        self._dirty = True
        self._preview_cache: OrderedDict[str, QPixmap] = OrderedDict()
        layout = QVBoxLayout(self)
        self.filter = QComboBox()
        self.filter.addItem("Trucks en trailers", "both")
        self.filter.addItem("Trucks", "truck")
        self.filter.addItem("Trailers", "trailer")
        self.list = QListWidget()
        self.preview = QLabel("Open een asset om de preview te laden")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setMinimumHeight(160)
        self.details = QLabel(); self.details.setWordWrap(True)
        layout.addWidget(self.filter); layout.addWidget(self.list, 1); layout.addWidget(self.preview); layout.addWidget(self.details)
        self.filter.currentIndexChanged.connect(self._filter_changed)
        self.list.currentItemChanged.connect(self._show_current)
        self.list.itemDoubleClicked.connect(lambda item: self.vehicleActivated.emit(item.data(Qt.ItemDataRole.UserRole).id))

    @property
    def is_loaded(self):
        return self._loaded

    @property
    def cache_size(self):
        return len(self._preview_cache)

    def showEvent(self, event):
        if not self._loaded or self._dirty:
            self.refresh()
        super().showEvent(event)

    def _filter_changed(self):
        self._dirty = True
        if self.isVisible():
            self.refresh()

    def refresh(self):
        self.list.setUpdatesEnabled(False)
        self.list.clear()
        for vehicle in self.catalog.templates(self.filter.currentData()):
            item = QListWidgetItem(f"{vehicle.manufacturer} — {vehicle.name}")
            item.setData(Qt.ItemDataRole.UserRole, vehicle)
            self.list.addItem(item)
        self.list.setUpdatesEnabled(True)
        self._loaded = True
        self._dirty = False

    def _preview_for(self, path):
        key = str(path)
        if key in self._preview_cache:
            pixmap = self._preview_cache.pop(key)
            self._preview_cache[key] = pixmap
            return pixmap
        pixmap = QPixmap(key)
        if not pixmap.isNull():
            pixmap = pixmap.scaled(300, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self._preview_cache[key] = pixmap
            if len(self._preview_cache) > self.CACHE_LIMIT:
                self._preview_cache.popitem(last=False)
        return pixmap

    def _show_current(self, current, previous):
        if current is None:
            return
        vehicle = current.data(Qt.ItemDataRole.UserRole)
        path = self.catalog.database_dir.parents[1] / vehicle.preview
        pixmap = self._preview_for(path)
        if pixmap.isNull():
            self.preview.setPixmap(QPixmap()); self.preview.setText("Preview-asset ontbreekt")
        else:
            self.preview.setText(""); self.preview.setPixmap(pixmap)
        self.details.setText(f"{vehicle.model}\n{', '.join(vehicle.chassis)}\n{vehicle.game_path}")
