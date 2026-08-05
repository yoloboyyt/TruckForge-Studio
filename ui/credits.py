from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QDialog, QLabel, QPushButton, QVBoxLayout

from assets.builtin.indexer import ATTRIBUTION


class CreditsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent); self.setWindowTitle("Credits"); self.resize(560, 320)
        layout=QVBoxLayout(self); title=QLabel("Built-in Carsmaniac Templates"); title.setStyleSheet("font-size:20px;font-weight:600")
        credit=QLabel(ATTRIBUTION); credit.setWordWrap(True)
        link=QPushButton("Carsmaniac / Paint Job Packer"); link.clicked.connect(lambda:QDesktopServices.openUrl(QUrl("https://github.com/Carsmaniac/paintjob-packer")))
        close=QPushButton("Sluiten"); close.clicked.connect(self.accept)
        layout.addWidget(title); layout.addWidget(credit); layout.addWidget(link); layout.addStretch(); layout.addWidget(close)
