from PySide6.QtCore import QUrl, Signal
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import QDialog, QFileDialog, QLabel, QPushButton, QVBoxLayout


class SteamHelpDialog(QDialog):
    autoSearchRequested = Signal()
    directorySelected = Signal(str)

    def __init__(self, discovery, parent=None):
        super().__init__(parent); self.discovery=discovery; self.setWindowTitle("Gamemap vinden via Steam"); self.resize(640,480)
        layout=QVBoxLayout(self); steps="\n".join(("1. Open Steam.","2. Ga naar Bibliotheek.","3. Klik met rechts op Euro Truck Simulator 2 of American Truck Simulator.","4. Kies Beheren.","5. Kies Lokale bestanden bekijken.","6. Steam opent nu de installatiemap.","7. Kopieer het pad of selecteer deze map in TruckForge Studio.")); layout.addWidget(QLabel(steps)); warning=QLabel("Selecteer de hoofdmap waarin het uitvoerbare gamebestand en de gamearchieven staan. Selecteer niet de mod-map in Documenten."); warning.setWordWrap(True); warning.setStyleSheet("color:#d4af37;font-weight:600"); layout.addWidget(warning); layout.addWidget(QLabel("Game-installatiemap:\nSteamLibrary\\steamapps\\common\\Euro Truck Simulator 2\n\nGebruikers- en mod-map:\nDocuments\\Euro Truck Simulator 2"))
        auto = QPushButton("Automatisch zoeken"); auto.clicked.connect(self.autoSearchRequested.emit); layout.addWidget(auto)
        select = QPushButton("Gamemap selecteren"); select.clicked.connect(self._select); layout.addWidget(select)
        paste = QPushButton("Pad plakken"); paste.clicked.connect(lambda: self.directorySelected.emit(QGuiApplication.clipboard().text().strip())); layout.addWidget(paste)
        steam=QPushButton("Steam openen"); steam.clicked.connect(lambda:QDesktopServices.openUrl(QUrl("steam://open/games"))); layout.addWidget(steam); back=QPushButton("Terug naar koppelen"); back.clicked.connect(self.accept); layout.addWidget(back)

    def _select(self):
        directory = QFileDialog.getExistingDirectory(self, "Gamemap selecteren")
        if directory:
            self.directorySelected.emit(directory)
