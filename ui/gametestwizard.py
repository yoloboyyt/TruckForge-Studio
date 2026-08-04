from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QComboBox, QFormLayout, QLabel, QLineEdit, QPushButton, QTextEdit, QVBoxLayout,
    QWizard, QWizardPage,
)

from validation.game_validation import MANUAL_CHECKS


CHECK_LABELS = {
    "paintjob_visible": "Paintjob zichtbaar", "uv_alignment": "UV-uitlijning correct",
    "cabin_variant": "Cabinevariant correct", "chassis_variant": "Chassisvariant correct",
    "colors": "Kleuren correct", "transparency": "Transparantie correct",
    "thumbnail": "Thumbnail correct", "crash_free": "Game crashvrij",
}


class SelectionPage(QWizardPage):
    def __init__(self, catalog):
        super().__init__(); self.catalog = catalog; self.setTitle("Game en voertuig")
        form = QFormLayout(self); self.game = QComboBox(); self.game.addItems(("ETS2", "ATS")); self.vehicle = QComboBox()
        form.addRow("Game", self.game); form.addRow("Voertuig", self.vehicle); self.game.currentTextChanged.connect(self.refresh); self.refresh()

    def refresh(self):
        self.vehicle.clear()
        for item in self.catalog.templates():
            if item.game.upper() == self.game.currentText(): self.vehicle.addItem(item.name, item)


class VariantPage(QWizardPage):
    def __init__(self):
        super().__init__(); self.setTitle("Variant en echte assets"); form = QFormLayout(self)
        self.cabin=QComboBox(); self.chassis=QComboBox(); self.template=QLineEdit(); self.game_version=QLineEdit(); self.asset_version=QLineEdit(); self.asset_source=QLineEdit()
        for label, widget in (("Cabine",self.cabin),("Chassis",self.chassis),("Echte UV-template",self.template),("Exacte gameversie",self.game_version),("Assetversie",self.asset_version),("Assetbron",self.asset_source)): form.addRow(label,widget)
        for field in (self.template, self.game_version, self.asset_version, self.asset_source): field.textChanged.connect(self.completeChanged)

    def initializePage(self):
        vehicle=self.wizard().selection.vehicle.currentData(); self.cabin.clear(); self.cabin.addItems(vehicle.cabins or ("standaard",)); self.chassis.clear(); self.chassis.addItems(vehicle.chassis or ("standaard",)); self.template.setText(vehicle.uv_template); self.asset_source.setText(str(vehicle.metadata.get("source_file") or vehicle.metadata.get("source_format") or ""))

    def isComplete(self):
        return all((Path(self.template.text()).is_file(), self.game_version.text().strip(), self.asset_version.text().strip(), self.asset_source.text().strip()))


class ExportPage(QWizardPage):
    def __init__(self, context):
        super().__init__(); self.context=context; self.report=None; self.setTitle("Exporteren, installeren en testen"); layout=QVBoxLayout(self); self.status=QTextEdit(); self.status.setReadOnly(True); retry=QPushButton("Lees game.log.txt opnieuw"); retry.clicked.connect(self.run_test); layout.addWidget(QLabel("De testmod wordt geïnstalleerd. Activeer hem in de game, controleer het voertuig, sluit de game en lees daarna de log opnieuw.")); layout.addWidget(self.status); layout.addWidget(retry)

    def initializePage(self): self.run_test(True)

    def run_test(self, launch=False):
        try:
            vehicle=self.wizard().selection.vehicle.currentData(); result=self.context.editor_workflow.select_vehicle(vehicle.id); project=result.project; project.name=f"TruckForge RC test {vehicle.id}"; result.background.pixmap.fill(QColor("#174a7e")); painter=QPainter(result.background.pixmap); painter.setPen(QPen(QColor("#d4af37"), max(8,result.background.height//12))); painter.drawLine(0,result.background.height,result.background.width,0); painter.end(); self.report=self.context.game_validation.test_mod(project, launch=launch); self.status.setText(f"Mod: {self.report.installed_mod}\nGame log gelezen: {'ja' if self.report.game_tested else 'nee'}\nFouten: {len(self.report.errors)}")
        except Exception as error: self.report=None; self.status.setText(str(error))


class ManualPage(QWizardPage):
    def __init__(self):
        super().__init__(); self.setTitle("Handmatige bevestiging"); form=QFormLayout(self); self.answers={}
        for key in MANUAL_CHECKS: combo=QComboBox(); combo.addItems(("Nee","Ja")); self.answers[key]=combo; form.addRow(CHECK_LABELS[key],combo)


class ResultPage(QWizardPage):
    def __init__(self): super().__init__(); self.setTitle("Validatierapport"); layout=QVBoxLayout(self); self.report=QTextEdit(); self.report.setReadOnly(True); layout.addWidget(self.report)
    def initializePage(self):
        wizard=self.wizard(); vehicle=wizard.selection.vehicle.currentData(); page=wizard.variant; preliminary=wizard.export.report
        if preliminary is None: self.report.setText("Export of structurele validatie is mislukt."); return
        confirmations={key: combo.currentText()=="Ja" for key,combo in wizard.manual.answers.items()}
        record=wizard.context.game_validation.certify(wizard.context.project.current, preliminary, confirmations, page.game_version.text(), page.cabin.currentText(), page.chassis.currentText(), page.asset_version.text(), page.template.text(), page.asset_source.text()); self.report.setText("\n".join((f"Status: {record['status']}",f"Game: {record['game']} {record['game_version']}",f"Voertuig: {record['vehicle_id']}",f"Cabine: {record['cabin']}",f"Chassis: {record['chassis']}",f"Build: {record['build']}",f"Handtekening: {record['signature']}")))


class GameTestWizard(QWizard):
    def __init__(self, context, parent=None):
        super().__init__(parent); self.context=context; self.setWindowTitle("Handmatige gamevalidatie"); self.resize(800,600); self.selection=SelectionPage(context.catalog); self.variant=VariantPage(); self.export=ExportPage(context); self.manual=ManualPage(); self.result=ResultPage()
        for page in (self.selection,self.variant,self.export,self.manual,self.result): self.addPage(page)
