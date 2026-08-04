from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QGridLayout, QLabel, QPushButton, QVBoxLayout,
)

from assets.catalog_service import AssetCatalogService


class AssetManagerDialog(QDialog):
    importRequested = Signal()

    def __init__(self, service: AssetCatalogService, parent=None):
        super().__init__(parent)
        self.service = service
        self.setWindowTitle("Asset Manager")
        self.setMinimumSize(560, 420)
        layout = QVBoxLayout(self)
        title = QLabel("Geïnstalleerde assets")
        title.setStyleSheet("font-size:18px;font-weight:600;")
        layout.addWidget(title)
        self.grid = QGridLayout()
        layout.addLayout(self.grid)
        layout.addStretch()
        import_button = QPushButton("Importeer ETS2/ATS Assets...")
        import_button.clicked.connect(self.importRequested)
        layout.addWidget(import_button)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.refresh()

    def refresh(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for row, status in enumerate(self.service.statuses()):
            warning = "" if status.complete else "  ⚠ Niet compleet"
            self.grid.addWidget(QLabel(status.name), row, 0)
            self.grid.addWidget(QLabel(f"{status.installed} / {status.total}{warning}"), row, 1)
