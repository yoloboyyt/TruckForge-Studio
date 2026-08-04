from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QTextEdit, QVBoxLayout


class UserErrorDialog(QDialog):
    def __init__(self, title, error, diagnostics, log_directory: Path | None = None, parent=None):
        super().__init__(parent); self.setWindowTitle(title); self.resize(680,460)
        self.diagnostics = diagnostics
        layout=QVBoxLayout(self)
        message=str(error); file=getattr(error,"filename",None) or "Niet vastgesteld"
        layout.addWidget(QLabel(f"<b>Wat ging er fout?</b><br>{message}"))
        layout.addWidget(QLabel(f"<b>Bestand</b><br>{file}"))
        layout.addWidget(QLabel("<b>Waarschijnlijke oorzaak</b><br>Een bestand ontbreekt, een pad is ongeldig of een externe tool kon het bestand niet verwerken."))
        layout.addWidget(QLabel("<b>Wat kunt u doen?</b><br>Controleer de ingestelde game- en packerpaden, importeer de echte assets opnieuw en probeer daarna opnieuw."))
        details=QTextEdit(); details.setReadOnly(True); details.setPlainText(diagnostics + "\n\nFout:\n" + repr(error)); layout.addWidget(details)
        copy=QPushButton("Kopieer diagnostiek"); copy.clicked.connect(lambda: QGuiApplication.clipboard().setText(details.toPlainText())); layout.addWidget(copy)
        if log_directory:
            open_logs=QPushButton("Open logmap"); open_logs.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(str(log_directory)))); layout.addWidget(open_logs)
