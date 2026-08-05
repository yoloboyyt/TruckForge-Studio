from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QCheckBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QPushButton, QVBoxLayout, QWizard, QWizardPage,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication

from ui.steamhelp import SteamHelpDialog


class ConnectionPage(QWizardPage):
    def __init__(self, context):
        super().__init__(); self.context=context; self.setTitle("Koppel je Truck Simulator"); self.setSubTitle("Koppel een geldige game-installatie. De documenten- en modmap worden afzonderlijk ingesteld.")
        layout=QVBoxLayout(self); self.results=QListWidget(); self.last_diagnostic=""; layout.addWidget(self.results)
        row=QHBoxLayout(); auto=QPushButton("Automatisch zoeken"); auto.clicked.connect(self.auto_search); ets=QPushButton("Euro Truck Simulator 2 koppelen"); ets.clicked.connect(lambda:self.browse("ETS2")); ats=QPushButton("American Truck Simulator koppelen"); ats.clicked.connect(lambda:self.browse("ATS")); row.addWidget(auto); row.addWidget(ets); row.addWidget(ats); layout.addLayout(row)
        help_button=QPushButton("Hoe vind ik mijn gamemap via Steam?"); help_button.clicked.connect(self._open_help); layout.addWidget(help_button)
        diagnostics = QPushButton("Diagnostiek kopiëren")
        diagnostics.clicked.connect(lambda: QGuiApplication.clipboard().setText(self.last_diagnostic))
        layout.addWidget(diagnostics)
        later=QPushButton("Later instellen"); later.clicked.connect(self._later); layout.addWidget(later); self.auto_search()

    def auto_search(self):
        saved=(self.context.settings.get("ets2_installation"),self.context.settings.get("ats_installation")); found=self.context.game_connections.discovery.discover(saved); self.results.clear()
        if not found: self.results.addItem("TruckForge Studio kon de game niet automatisch vinden. Gebruik de Steam-uitleg om de installatiemap te openen.")
        for item in found:
            status="✓ Geldige installatie" if item.valid else f"✕ Ongeldig — ontbreekt: {', '.join(item.missing)}"; row=QListWidgetItem(f"{item.game}\n{item.path}\n{status}"); row.setData(Qt.ItemDataRole.UserRole,item); self.results.addItem(row)
            if item.valid: self.context.game_connections.connect(item.game,item.path)
        self.completeChanged.emit()

    def browse(self,game):
        value=QFileDialog.getExistingDirectory(self,f"Selecteer {game}-installatiemap")
        if not value:return
        try:self.context.game_connections.connect(game,value); self.auto_search()
        except ValueError as error:
            self.last_diagnostic = str(error)
            self.results.addItem(
                f"{error}\nOplossing: blader opnieuw naar de hoofdmap die bin en base.scs bevat, "
                "of open de Steam-uitleg."
            )

    def _open_help(self):
        dialog = SteamHelpDialog(self.context.game_connections.discovery, self)
        dialog.autoSearchRequested.connect(self.auto_search)
        dialog.directorySelected.connect(self._connect_detected_path)
        dialog.exec()

    def _connect_detected_path(self, path):
        for game in ("ETS2", "ATS"):
            result = self.context.game_connections.discovery.validate(game, Path(path))
            if result.valid:
                self.context.game_connections.connect(game, path)
                self.auto_search()
                return
        self.last_diagnostic = f"Geen geldige ETS2- of ATS-installatie gevonden in: {path}"
        self.results.addItem(self.last_diagnostic)

    def isComplete(self):
        return any(connection and connection.valid for connection in (self.context.game_connections.linked("ETS2"),self.context.game_connections.linked("ATS")))

    def _later(self): self.context.settings.set("game_connection_deferred",True); self.wizard().reject()


class AssetLocationsPage(QWizardPage):
    FIELD_LABELS=(("ets2_documents","ETS2-documentenmap"),("ats_documents","ATS-documentenmap"),("ets2_mod_directory","ETS2-modmap"),("ats_mod_directory","ATS-modmap"),("scs_packer_path","Officiële SCS Game Archive Packer"),("template_libraries","Templatebibliotheken (; gescheiden)"),("carsmaniac_template_paths","Carsmaniac Template Packs (; gescheiden)"),("paintjob_packer_paths","Paint Job Packer-map (; gescheiden)"),("project_directory","Projectmap"),("cache_directory","Cachemap"),("temporary_build_directory","Tijdelijke buildmap"),("backup_directory","Back-upmap"))
    def __init__(self,context):
        super().__init__(); self.context=context; self.setTitle("Game, assets en opslag"); form=QFormLayout(self); self.fields={}; self.statuses={}
        for key,label in self.FIELD_LABELS:
            value=context.settings.get(key,[] if key in ("template_libraries","carsmaniac_template_paths","paintjob_packer_paths") else ""); text=";".join(value) if isinstance(value,list) else str(value); field=QLineEdit(text); browse=QPushButton("Bladeren..."); browse.clicked.connect(lambda checked=False,k=key,f=field:self._browse(k,f)); status=QLabel(); field.textChanged.connect(lambda text,k=key,s=status:self._status(k,text,s)); row=QHBoxLayout(); row.addWidget(field,1); row.addWidget(browse); row.addWidget(status); form.addRow(label,row); self.fields[key]=field; self.statuses[key]=status; self._status(key,text,status)
        self.backups=QCheckBox("Automatische back-ups"); self.backups.setChecked(bool(context.settings.get("automatic_backups",True))); form.addRow("Back-ups",self.backups)
    def _browse(self,key,field):
        if key=="scs_packer_path": value=QFileDialog.getOpenFileName(self,"Selecteer scs_packer")[0]
        else:value=QFileDialog.getExistingDirectory(self,"Selecteer map")
        if value:
            if key in ("template_libraries","carsmaniac_template_paths","paintjob_packer_paths") and field.text().strip():field.setText(field.text()+";"+value)
            else:field.setText(value)
    def _status(self,key,text,label):
        values=[item.strip() for item in text.split(";") if item.strip()] if key in ("template_libraries","carsmaniac_template_paths","paintjob_packer_paths") else [text.strip()] if text.strip() else []
        if not values: label.setText("ℹ Optioneel" if key in ("scs_packer_path","template_libraries") else "⚠ Niet ingesteld")
        elif all(Path(value).exists() for value in values): label.setText("✓ Gevonden")
        else: label.setText("✕ Ongeldig")


class GameConnectionWizard(QWizard):
    def __init__(self,context,parent=None):
        super().__init__(parent); self.context=context; self.setWindowTitle("Koppel je Truck Simulator"); self.resize(850,620); self.connection=ConnectionPage(context); self.locations=AssetLocationsPage(context); self.addPage(self.connection); self.addPage(self.locations)
    def accept(self):
        values={key:field.text().strip() for key,field in self.locations.fields.items()};
        for key in ("template_libraries","carsmaniac_template_paths","paintjob_packer_paths"): values[key]=[item.strip() for item in values[key].split(";") if item.strip()]
        values["automatic_backups"]=self.locations.backups.isChecked(); values["first_run_completed"]=True; values["game_connection_deferred"]=False; self.context.settings.set_many(values); packer=values.get("scs_packer_path"); self.context.scs_packer.configured=Path(packer) if packer else None
        for library in values["template_libraries"]:
            try:self.context.template_libraries.add_library(library)
            except ValueError:pass
        for library in values["carsmaniac_template_paths"]:
            try:self.context.carsmaniac_template_provider.connect(library)
            except ValueError:pass
        for directory in values["paintjob_packer_paths"]:
            try:self.context.paintjob_packer_provider.connect(directory)
            except ValueError:pass
        super().accept()
