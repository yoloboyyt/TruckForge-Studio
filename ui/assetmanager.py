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
    paintJobPackerRequested = Signal()
    carsmaniacRequested = Signal()

    def __init__(self, service: AssetCatalogService, settings=None, packer=None, parent=None, context=None):
        super().__init__(parent)
        self.service = service
        self.settings = settings
        self.packer = packer
        self.context = context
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
        sources = QGridLayout()
        for row, (label, key) in enumerate((
            ("Paint Job Packer-data", "paintjob_packer"),
            ("Carsmaniac UV-templates", "carsmaniac"),
            ("Game-assets", "game_assets"),
            ("Gebruikerstemplates", "template_libraries"),
        )):
            records = [item for item in (settings.get("external_sources", []) if settings else [])
                       if str(item.get("key", "")).startswith(key)]
            sources.addWidget(QLabel(label), row, 0)
            sources.addWidget(QLabel("gekoppeld" if records else "niet gekoppeld"), row, 1)
        layout.addLayout(sources)
        external = settings.get("external_sources", []) if settings else []
        pjp_record = next((item for item in external if item.get("key") == "paintjob_packer"), {})
        cars_records = [item for item in external if str(item.get("key", "")).startswith("carsmaniac:")]
        summary = QLabel(
            f"Voertuigen gevonden: {pjp_record.get('vehicles_found', 0)}\n"
            f"Carsmaniac-templates: {sum(item.get('templates_found', 0) for item in cars_records)}\n"
            f"Exact gekoppeld: {sum(item.get('exact_linked', 0) for item in cars_records)}\n"
            f"Bevestiging vereist: {sum(item.get('confirmation_required', 0) for item in cars_records)}\n"
            f"Ontbrekend/niet gekoppeld: {sum(item.get('unmatched', 0) for item in cars_records)}"
        )
        layout.addWidget(summary)
        builtin = QLabel(self._builtin_summary())
        builtin.setWordWrap(True)
        layout.addWidget(builtin)
        pjp = QPushButton("Paint Job Packer koppelen")
        pjp.clicked.connect(self.paintJobPackerRequested)
        carsmaniac = QPushButton("Carsmaniac Template Pack koppelen")
        carsmaniac.clicked.connect(self.carsmaniacRequested)
        changed = QPushButton("Controleren op gewijzigde bronbestanden")
        changed.clicked.connect(lambda: self.scanRequested.emit("external_sources"))
        layout.addWidget(pjp); layout.addWidget(carsmaniac); layout.addWidget(changed)
        layout.addStretch()
        import_button = QPushButton("Importeer ETS2/ATS Assets...")
        import_button.clicked.connect(self.importRequested)
        layout.addWidget(import_button)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.refresh()

    def _builtin_summary(self):
        credit = "ETS2 and ATS template packs created by Carsmaniac. Used with permission. Carsmaniac retains ownership of the original template assets."
        if self.context is None or not self.context.builtin_templates.available:
            return f"Built-in Carsmaniac Templates\nStatus: niet inbegrepen (Standard Edition)\n{credit}"
        lines=["Built-in Carsmaniac Templates", credit]
        totals={"files":0,"png":0,"psd":0,"trucks":set(),"trailers":set(),"accessories":0}
        for game in ("ETS2","ATS"):
            index=self.context.builtin_templates.load_index(game); records=index.get("records",[]); lines.append(f"{game}-bestanden: {len(records)}")
            totals["files"]+=len(records); totals["png"]+=sum(x["file_type"]=="png" for x in records); totals["psd"]+=sum(x["file_type"]=="psd" for x in records); totals["accessories"]+=sum(x["classification"]=="accessory_template" for x in records)
            totals["trucks"].update(x["model"] for x in records if x["vehicle_type"]=="truck"); totals["trailers"].update(x["model"] for x in records if x["vehicle_type"]=="trailer")
        status=self.context.builtin_template_status
        lines.extend((f"Trucks: {len(totals['trucks'])} | Trailers: {len(totals['trailers'])} | Accessoires: {totals['accessories']}",f"PNG: {totals['png']} | PSD: {totals['psd']}",f"Exact gekoppeld: {status['exact']} | Controle vereist: {status['review']} | Niet gekoppeld: {status['unmatched']}","Indexversie: 1"))
        return "\n".join(lines)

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
