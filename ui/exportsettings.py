from pathlib import Path

from PySide6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QVBoxLayout,
)


class ExportSettingsDialog(QDialog):
    def __init__(self, project, parent=None):
        super().__init__(parent)
        self.project = project
        self.setWindowTitle("Projectinstellingen")
        layout = QVBoxLayout(self)
        self.auto_export = QCheckBox("Auto Export bij Ctrl+S")
        self.auto_export.setChecked(bool(project.metadata.get("auto_export", False)))
        layout.addWidget(self.auto_export)
        layout.addWidget(QLabel("Game mod-map (leeg = standaard Documents-map):"))
        row = QHBoxLayout()
        self.mod_directory = QLineEdit(str(project.metadata.get("mod_directory", "")))
        browse = QPushButton("Bladeren...")
        browse.clicked.connect(self._browse)
        row.addWidget(self.mod_directory, 1)
        row.addWidget(browse)
        layout.addLayout(row)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _browse(self):
        value = QFileDialog.getExistingDirectory(self, "Selecteer game mod-map")
        if value:
            self.mod_directory.setText(value)

    def accept(self):
        self.project.metadata["auto_export"] = self.auto_export.isChecked()
        value = self.mod_directory.text().strip()
        if value:
            self.project.metadata["mod_directory"] = str(Path(value))
        else:
            self.project.metadata.pop("mod_directory", None)
        self.project.modified = True
        super().accept()
