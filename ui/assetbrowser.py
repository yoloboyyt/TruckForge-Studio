from collections import OrderedDict
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QListWidget, QPushButton, QTreeWidget, QTreeWidgetItem,
    QVBoxLayout, QWidget,
)


class AssetBrowser(QWidget):
    vehicleActivated=Signal(str); importRequested=Signal(); templateLibraryRequested=Signal(); carsmaniacRequested=Signal(); paintJobPackerRequested=Signal(); looseTemplateRequested=Signal(str); assetManagerRequested=Signal(); rescanRequested=Signal()
    CACHE_LIMIT=24
    CATEGORIES=("🚛 Trucks","🚚 Trailers","🎨 Paintjobs","📁 Templates","🖼 Assets","⭐ Favorieten","🕘 Recent")

    def __init__(self,catalog,project_root=None,settings=None):
        super().__init__(); self.catalog=catalog; self.project_root=Path(project_root or catalog.database_dir.parents[1]); self.settings=settings; self.game=None; self._loaded=False; self._dirty=True; self._preview_cache=OrderedDict()
        layout=QVBoxLayout(self); self.welcome=QLabel("Selecteer eerst ETS2 of ATS in de centrale Game-selector."); self.welcome.setWordWrap(True); layout.addWidget(self.welcome)
        row=QHBoxLayout(); self.navigation=QListWidget(); self.navigation.addItems(self.CATEGORIES); self.navigation.setFixedWidth(135); self.tree=QTreeWidget(); self.tree.setHeaderLabels(("Asset","Status")); row.addWidget(self.navigation); row.addWidget(self.tree,1); layout.addLayout(row,1)
        self.preview=QLabel("Selecteer een asset"); self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter); self.preview.setMinimumHeight(130); self.details=QLabel(); self.details.setWordWrap(True); layout.addWidget(self.preview); layout.addWidget(self.details)
        actions=QHBoxLayout(); self.carsmaniac_button=QPushButton("Carsmaniac Template Pack koppelen"); self.library_button=QPushButton("Templatebibliotheek koppelen"); self.loose_button=QPushButton("Losse template importeren"); self.pjp_button=QPushButton("Paint Job Packer koppelen"); self.retry_button=QPushButton("Opnieuw zoeken");
        for button in (self.carsmaniac_button,self.library_button,self.loose_button,self.pjp_button,self.retry_button): actions.addWidget(button); button.hide()
        layout.addLayout(actions); self.navigation.currentRowChanged.connect(self._category_changed); self.tree.itemClicked.connect(self._item_clicked); self.tree.currentItemChanged.connect(self._show_current); self.carsmaniac_button.clicked.connect(self.carsmaniacRequested); self.library_button.clicked.connect(self.templateLibraryRequested); self.loose_button.clicked.connect(self._loose); self.pjp_button.clicked.connect(self.paintJobPackerRequested); self.retry_button.clicked.connect(self.rescanRequested)

    @property
    def is_loaded(self): return self._loaded
    @property
    def cache_size(self): return len(self._preview_cache)
    @property
    def item_count(self): return sum(self.tree.topLevelItem(index).childCount() or 1 for index in range(self.tree.topLevelItemCount()))

    def set_game(self,game): self.game=game; self._dirty=True; self.welcome.setVisible(not bool(game)); self.tree.setVisible(bool(game)); self.navigation.setVisible(bool(game)); self.refresh()
    def showEvent(self,event):
        if not self._loaded or self._dirty:self.refresh()
        super().showEvent(event)
    def refresh(self):
        self.tree.clear(); self._loaded=True; self._dirty=False
        if not self.game:return
        if self.navigation.currentRow()<0:self.navigation.setCurrentRow(0)
        self._populate(self.navigation.currentRow())
    def _category_changed(self,index):
        if self.game:self.tree.clear(); self._populate(index)
    def _vehicles(self,kind=None): return [item for item in self.catalog.templates(kind or "both") if item.game.upper()==self.game]
    def _populate(self,index):
        if index in (0,1):
            kind="truck" if index==0 else "trailer"; brands={}
            for vehicle in self._vehicles(kind): brands.setdefault(vehicle.manufacturer or "Onbekend",[]).append(vehicle)
            for brand,vehicles in sorted(brands.items()):
                parent=QTreeWidgetItem((brand,"")); self.tree.addTopLevelItem(parent)
                for vehicle in sorted(vehicles,key=lambda item:item.name.casefold()): self._vehicle_item(parent,vehicle)
        elif index==2:
            for vehicle in self._vehicles():
                for paintjob in vehicle.paintjobs: QTreeWidgetItem(self.tree,(f"{vehicle.name} — {paintjob}","✓ Beschikbaar"))
        elif index==3:
            groups={"✓ Geïnstalleerd":[],"⚠ Ontbreekt":[]}
            for vehicle in self._vehicles(): groups["✓ Geïnstalleerd" if self._available(vehicle.uv_template) else "⚠ Ontbreekt"].append(vehicle)
            for label,vehicles in groups.items():
                parent=QTreeWidgetItem((label,str(len(vehicles)))); self.tree.addTopLevelItem(parent)
                for vehicle in vehicles:self._vehicle_item(parent,vehicle)
        elif index==4:
            for directory in self.catalog.extension_dirs: QTreeWidgetItem(self.tree,(str(directory),"✓ Gekoppeld" if directory.exists() else "✕ Ongeldig"))
        elif index in (5,6):
            key="favorite_vehicle_ids" if index==5 else "recent_vehicle_ids"; ids=self.settings.get(key,[]) if self.settings else []
            for vehicle_id in ids:
                vehicle=self.catalog.get(vehicle_id)
                if vehicle and vehicle.game.upper()==self.game:self._vehicle_item(self.tree,vehicle)
        self.tree.expandToDepth(0)
    def _vehicle_item(self,parent,vehicle):
        available=self._available(vehicle.uv_template); status="✓ Template beschikbaar" if available else "⚠ Template ontbreekt"; item=QTreeWidgetItem(parent,(vehicle.name,status)); item.setData(0,Qt.ItemDataRole.UserRole,vehicle)
    def _item_clicked(self,item,column):
        vehicle=item.data(0,Qt.ItemDataRole.UserRole)
        if vehicle and self._available(vehicle.uv_template):
            self._remember(vehicle.id); self.vehicleActivated.emit(vehicle.id)
    def _show_current(self,current,previous):
        for button in (self.carsmaniac_button,self.library_button,self.loose_button,self.pjp_button,self.retry_button):button.hide()
        if current is None:return
        vehicle=current.data(0,Qt.ItemDataRole.UserRole)
        if not vehicle:return
        pixmap=self._preview_for(self._path(vehicle.preview)) if vehicle.preview else QPixmap()
        if pixmap.isNull():self.preview.setPixmap(QPixmap()); self.preview.setText("Preview niet geïnstalleerd")
        else:self.preview.setText(""); self.preview.setPixmap(pixmap)
        available=self._available(vehicle.uv_template)
        if available:self.details.setText(f"{vehicle.name}\n{vehicle.game_path}\nTemplate beschikbaar")
        else:
            self.details.setText("Voertuig gevonden, maar UV-template ontbreekt.\nEr wordt nooit automatisch een vermoedelijk verkeerde template gebruikt."); self.carsmaniac_button.show(); self.library_button.show(); self.loose_button.show(); self.pjp_button.show(); self.retry_button.show()
    def _loose(self):
        item=self.tree.currentItem(); vehicle=item.data(0,Qt.ItemDataRole.UserRole) if item else None
        if vehicle:self.looseTemplateRequested.emit(vehicle.id)
    def _remember(self,vehicle_id):
        if not self.settings:return
        recent=[item for item in self.settings.get("recent_vehicle_ids",[]) if item!=vehicle_id]; recent.insert(0,vehicle_id); self.settings.set("recent_vehicle_ids",recent[:20])
    def _available(self,value): return bool(value) and self._path(value).is_file()
    def _path(self,value):
        path=Path(value); return path if path.is_absolute() else self.project_root/path
    def _preview_for(self,path):
        key=str(path)
        if key in self._preview_cache: pixmap=self._preview_cache.pop(key); self._preview_cache[key]=pixmap; return pixmap
        pixmap=QPixmap(key)
        if not pixmap.isNull():
            pixmap=pixmap.scaled(300,130,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation); self._preview_cache[key]=pixmap
            if len(self._preview_cache)>self.CACHE_LIMIT:self._preview_cache.popitem(last=False)
        return pixmap
