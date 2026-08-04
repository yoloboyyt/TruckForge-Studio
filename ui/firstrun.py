from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QHBoxLayout,
    QLineEdit, QPushButton, QVBoxLayout,
)


FIELDS = (
    ("ets2_installation", "ETS2-installatiemap"),
    ("ats_installation", "ATS-installatiemap"),
    ("ets2_mod_directory", "ETS2-modmap"),
    ("ats_mod_directory", "ATS-modmap"),
    ("scs_packer_path", "Officiële SCS-packer"),
    ("project_directory", "Projectmap"),
    ("temporary_build_directory", "Tijdelijke buildmap"),
)


class FirstRunSetupDialog(QDialog):
    def __init__(self, settings, parent=None, first_run=True):
        super().__init__(parent)
        self.settings = settings
        self.first_run = first_run
        self.setWindowTitle("Eerste configuratie — TruckForge Studio" if first_run else "Paden en back-ups")
        self.setMinimumWidth(720)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.fields = {}
        for key, label in FIELDS:
            field = QLineEdit(str(settings.get(key, "")))
            browse = QPushButton("Bladeren...")
            browse.clicked.connect(lambda checked=False, target=field, file=key == "scs_packer_path": self._browse(target, file))
            row = QHBoxLayout(); row.addWidget(field, 1); row.addWidget(browse)
            form.addRow(label, row)
            self.fields[key] = field
        layout.addLayout(form)
        self.backups = QCheckBox("Automatische back-ups vóór opslaan en exporteren")
        self.backups.setChecked(bool(settings.get("automatic_backups", True)))
        layout.addWidget(self.backups)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept); buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _browse(self, field, select_file):
        value = QFileDialog.getOpenFileName(self, "Selecteer bestand")[0] if select_file else QFileDialog.getExistingDirectory(self, "Selecteer map")
        if value: field.setText(value)

    def accept(self):
        for key, field in self.fields.items():
            self.settings.set(key, field.text().strip())
        self.settings.set("automatic_backups", self.backups.isChecked())
        self.settings.set("first_run_completed", True)
        super().accept()
