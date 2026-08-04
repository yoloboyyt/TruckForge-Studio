from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QComboBox, QLabel, QListWidget, QListWidgetItem, QVBoxLayout, QWidget

from ets2.database.repository import TemplateRepository


class AssetBrowser(QWidget):
    vehicleActivated = Signal(str)

    def __init__(self, catalog: TemplateRepository):
        super().__init__()
        self.catalog = catalog
        layout = QVBoxLayout(self)
        self.filter = QComboBox(); self.filter.addItem("Trucks en trailers", "both"); self.filter.addItem("Trucks", "truck"); self.filter.addItem("Trailers", "trailer")
        self.list = QListWidget(); self.preview = QLabel("Geen preview"); self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter); self.preview.setMinimumHeight(160)
        self.details = QLabel(); self.details.setWordWrap(True)
        layout.addWidget(self.filter); layout.addWidget(self.list, 1); layout.addWidget(self.preview); layout.addWidget(self.details)
        self.filter.currentIndexChanged.connect(self.refresh)
        self.list.currentItemChanged.connect(self._show_current)
        self.list.itemDoubleClicked.connect(lambda item: self.vehicleActivated.emit(item.data(Qt.ItemDataRole.UserRole).id))
        self.refresh()

    def refresh(self):
        self.list.clear()
        for vehicle in self.catalog.templates(self.filter.currentData()):
            item = QListWidgetItem(f"{vehicle.manufacturer} — {vehicle.name}")
            item.setData(Qt.ItemDataRole.UserRole, vehicle); self.list.addItem(item)

    def _show_current(self, current, previous):
        if current is None: return
        vehicle = current.data(Qt.ItemDataRole.UserRole)
        path = self.catalog.database_dir.parents[1] / vehicle.preview
        pixmap = QPixmap(str(path))
        self.preview.setPixmap(pixmap.scaled(300, 160, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)) if not pixmap.isNull() else self.preview.setText("Preview-asset ontbreekt")
        self.details.setText(f"{vehicle.model}\n{', '.join(vehicle.chassis)}\n{vehicle.game_path}")
