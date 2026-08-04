from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QFileDialog, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QVBoxLayout,
)

from assets.catalog_service import AssetCatalogService


class AssetManagerDialog(QDialog):
    importRequested = Signal()
    scanRequested = Signal(str)

    def __init__(self, service: AssetCatalogService, settings=None, packer=None, parent=None):
        super().__init__(parent)
        self.service = service
        self.settings = settings
        self.packer = packer
        self.setWindowTitle("Asset Manager")
        self.setMinimumSize(560, 420)
        layout = QVBoxLayout(self)
        title = QLabel("Geïnstalleerde assets")
        title.setStyleSheet("font-size:18px;font-weight:600;")
        layout.addWidget(title)
        self.grid = QGridLayout()
        layout.addLayout(self.grid)
        layout.addWidget(QLabel("Officiële SCS Game Archive Packer:"))
        packer_row = QHBoxLayout()
        detected = str(packer.detect()) if packer and packer.detect() else ""
        self.packer_path = QLineEdit(detected)
        self.packer_path.setPlaceholderText("scs_packer(.exe) niet gevonden")
        browse = QPushButton("Bladeren...")
        browse.clicked.connect(self._browse_packer)
        save = QPushButton("Packerpad opslaan")
        save.clicked.connect(self._save_packer)
        packer_row.addWidget(self.packer_path, 1)
        packer_row.addWidget(browse)
        packer_row.addWidget(save)
        layout.addLayout(packer_row)
        scan_grid = QGridLayout()
        for index, (label, action) in enumerate((
            ("Scan game-assets", "game"), ("Scan templates", "templates"),
            ("Scan previews", "previews"), ("Cache vernieuwen", "cache"),
            ("Ontbrekende koppelingen herstellen", "links"),
            ("Volledige herindexering", "full"),
        )):
            button = QPushButton(label)
            button.clicked.connect(lambda checked=False, value=action: self.scanRequested.emit(value))
            scan_grid.addWidget(button, index // 2, index % 2)
        layout.addLayout(scan_grid)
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

    def _browse_packer(self):
        value, _ = QFileDialog.getOpenFileName(self, "Selecteer SCS Game Archive Packer")
        if value:
            self.packer_path.setText(value)

    def _save_packer(self):
        value = self.packer_path.text().strip()
        if self.settings is not None:
            self.settings.set("scs_packer_path", value)
        if self.packer is not None:
            from pathlib import Path
            self.packer.configured = Path(value).expanduser() if value else None
