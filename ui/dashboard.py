from PySide6.QtCore import Signal
from PySide6.QtWidgets import QGridLayout, QGroupBox, QLabel, QPushButton, QVBoxLayout, QWidget


class Dashboard(QWidget):
    newProjectRequested=Signal(); openProjectRequested=Signal(); scanRequested=Signal(); gameConnectRequested=Signal(); templateLibraryRequested=Signal(); assetManagerRequested=Signal()
    def __init__(self,context):
        super().__init__(); self.context=context; self.asset_catalog=context.asset_catalog; layout=QVBoxLayout(self); title=QLabel("Welkom bij TruckForge Studio"); title.setStyleSheet("font-size:26px;font-weight:600"); layout.addWidget(title); self.status=QGridLayout(); layout.addLayout(self.status); actions=QGroupBox("Snel starten"); grid=QGridLayout(actions)
        specs=(("Nieuw project",self.newProjectRequested),("Project openen",self.openProjectRequested),("Assetscan starten",self.scanRequested),("Game koppelen",self.gameConnectRequested),("Templatebibliotheek koppelen",self.templateLibraryRequested),("Asset Manager openen",self.assetManagerRequested))
        for index,(label,signal) in enumerate(specs): button=QPushButton(label); button.clicked.connect(signal); grid.addWidget(button,index//2,index%2)
        layout.addWidget(actions); self.recent_projects=QLabel("Laatste projecten: nog geen recente projecten"); self.recent_assets=QLabel("Recente assets: nog geen recente assets"); layout.addWidget(self.recent_projects); layout.addWidget(self.recent_assets); layout.addStretch(); self.refresh()
    def refresh(self):
        while self.status.count():
            item=self.status.takeAt(0)
            if item.widget():item.widget().deleteLater()
        row=0
        for game in ("ETS2", "ATS"):
            available = self.context.builtin_templates.available and bool(self.context.builtin_templates.load_index(game).get("records"))
            self.status.addWidget(QLabel(f"Built-in {game} templates"),row,0); self.status.addWidget(QLabel("beschikbaar" if available else "niet inbegrepen (Standard)"),row,1); row+=1
        for game in ("ETS2","ATS"):
            connection=self.context.game_connections.linked(game); self.status.addWidget(QLabel(f"{game}-status"),row,0); self.status.addWidget(QLabel("✓ Gekoppeld" if connection and connection.valid else "⚠ Niet gekoppeld"),row,1); row+=1
        for status in self.asset_catalog.statuses():
            if status.name in ("ETS2","ATS"):continue
            self.status.addWidget(QLabel(status.name),row,0); self.status.addWidget(QLabel(f"{status.installed} / {status.total}"),row,1); row+=1
