from PySide6.QtCore import Qt
from PySide6.QtGui import QAction

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFileDialog,
    QHBoxLayout,
    QVBoxLayout,
    QStatusBar,
    QDockWidget,
)

# =====================================================
# Editor
# =====================================================

from editor.core.canvas import Canvas
from editor.core.project import Project
from app.context import AppContext
from branding.manager import BrandManager

# =====================================================
# UI
# =====================================================

from ui.sidebar import Sidebar
from ui.toolbar import ToolBar
from ui.propertypanel import PropertyPanel
from ui.layerpanel import LayerPanel
from ui.new_skin_dialog import NewSkinDialog
from ui.colorpanel import ColorPanel
from ui.aipanel import AIPanel
from ai.manager import AIManager
from editor.layers.layer_factory import LayerFactory
from editor.layers.types import LayerType
from ui.assetbrowser import AssetBrowser

# =====================================================
# ETS2
# =====================================================

from ets2.template_manager import TemplateManager
from ets2.truck_manager import TruckManager
from ets2.template_loader import TemplateLoader


class MainWindow(QMainWindow):

    APP_NAME = ""

    VERSION = ""

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self):

        super().__init__()
        # -------------------------------------------------
        # Branding
        # -------------------------------------------------
        self.brand = BrandManager()

        self.setWindowTitle(
            f"{self.brand.app_name} - {self.brand.version}"
        )
        
        self.setWindowIcon(
            self.brand.icon()
        )

        self.resize(
            1800,
            1000,
        )

        self.setMinimumSize(
            1400,
            850,
        )

        self.template_loader = TemplateLoader()
        self.ai_manager = AIManager()

        # -------------------------------------------------
        # Core
        # -------------------------------------------------

        self.context = AppContext()
        self.project = Project()

        self.template_manager = TemplateManager()

        self.truck_manager = TruckManager()

        # -------------------------------------------------
        # Widgets
        # -------------------------------------------------

        self.canvas = None

        self.sidebar = None

        self.toolbar = None

        self.property_panel = None

        self.layer_panel = None
        self.color_panel = None

        self.status = None

        # -------------------------------------------------
        # Build
        # -------------------------------------------------

        self.build_ui()

        self.apply_theme()

        self.create_ai_dock()
        self.create_asset_dock()
        
    # =====================================================
    # Build UI
    # =====================================================

    def build_ui(self):

        # Menu
        self.create_menu()

        # Statusbar
        self.create_statusbar()

        # Layout
        self.create_layout()

    def create_ai_dock(self):
        self.ai_panel = AIPanel(self.context.catalog, self.ai_manager.available_providers())
        self.ai_panel.generateRequested.connect(self.generate_ai_layer)
        dock = QDockWidget("AI Builder", self)
        dock.setObjectName("AIBuilderDock")
        dock.setWidget(self.ai_panel)
        dock.setMinimumWidth(380)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, dock)
        dock.hide()
        dock.visibilityChanged.connect(
            lambda visible: self.toolbar.set_panel_active("ai", visible)
        )
        self.ai_dock = dock

    def create_asset_dock(self):
        self.asset_browser = AssetBrowser(self.context.catalog)
        self.asset_browser.vehicleActivated.connect(self.select_catalog_vehicle)
        dock = QDockWidget("Asset Browser", self)
        dock.setObjectName("AssetBrowserDock")
        dock.setWidget(self.asset_browser)
        dock.setMinimumWidth(340)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, dock)
        dock.hide()
        dock.visibilityChanged.connect(
            lambda visible: self.toolbar.set_panel_active("asset_browser", visible)
        )
        self.asset_dock = dock

    def select_catalog_vehicle(self, vehicle_id):
        selection = self.context.vehicle_selection.select(vehicle_id)
        project = self.context.project.current
        for layer in list(project.layers.all()):
            if layer.type == LayerType.TEMPLATE:
                project.layers.remove(layer)
        if selection.template_available:
            project.layers.add(LayerFactory.template(str(selection.template_path)))
        self.canvas.set_project(project)
        self.ai_panel.select_template(vehicle_id)
        self.refresh_ui()
        availability = "geladen" if selection.template_available else "metadata geladen; template-asset ontbreekt"
        self.set_status(f"{selection.vehicle.name}: {availability}.")

    def generate_ai_layer(self, request):
        try:
            if request.template_id:
                self.select_catalog_vehicle(request.template_id)
            result = self.ai_manager.generate(request)
            metadata = {
                "prompt": request.prompt,
                "negative_prompt": request.negative_prompt,
                "seed": request.seed,
                "steps": request.steps,
                "cfg": request.cfg,
                "provider": result.provider,
                "model": result.model,
                "generation_time": result.generation_time,
                "target": request.target,
                "template_id": request.template_id,
            }
            layer = LayerFactory.ai(result.image, metadata)
            self.canvas.add_layer(layer)
            self.canvas.select_item(layer)
            self.ai_panel.show_result(result.image)
            self.refresh_ui()
            self.set_status("AI-laag gegenereerd.")
        except Exception as error:
            self.ai_panel.show_error(str(error))
            self.set_status(f"AI-fout: {error}")
        
    # =====================================================
    # Statusbar
    # =====================================================

    def create_statusbar(self):

        self.status = QStatusBar()

        self.status.showMessage(
            "Klaar"
        )

        self.setStatusBar(
            self.status
        )
        
    # =====================================================
    # Status
    # =====================================================

    def set_status(
        self,
        message,
    ):

        if self.status is None:
            return

        self.status.showMessage(
            message
        )
    # =====================================================
    # Menu
    # =====================================================

    def create_menu(self):

        menu_bar = self.menuBar()

        # -------------------------------------------------
        # Bestand
        # -------------------------------------------------

        file_menu = menu_bar.addMenu("&Bestand")

        self.action_new_skin = QAction(
            "Nieuwe ETS2 Skin",
            self,
        )

        self.action_open = QAction(
            "Open afbeelding...",
            self,
        )

        self.action_save = QAction(
            "Opslaan",
            self,
        )

        self.action_exit = QAction(
            "Afsluiten",
            self,
        )

        self.action_new_skin.triggered.connect(
            self.new_skin
        )

        self.action_open.triggered.connect(
            self.open_image
        )

        self.action_save.triggered.connect(
            self.save_project
        )

        self.action_exit.triggered.connect(
            self.close
        )

        file_menu.addAction(self.action_new_skin)

        file_menu.addSeparator()

        file_menu.addAction(self.action_open)

        file_menu.addAction(self.action_save)

        file_menu.addSeparator()

        file_menu.addAction(self.action_exit)

        # -------------------------------------------------
        # Overige menu's
        # -------------------------------------------------

        edit_menu = menu_bar.addMenu("&Bewerken")
        self.action_undo = QAction("Ongedaan maken", self)
        self.action_undo.setShortcut("Ctrl+Z")
        self.action_undo.triggered.connect(self.undo)
        self.action_redo = QAction("Opnieuw", self)
        self.action_redo.setShortcuts(["Ctrl+Y", "Ctrl+Shift+Z"])
        self.action_redo.triggered.connect(self.redo)
        edit_menu.addAction(self.action_undo)
        edit_menu.addAction(self.action_redo)

        menu_bar.addMenu("&AI")

        menu_bar.addMenu("&ETS2")

        menu_bar.addMenu("&Export")

        menu_bar.addMenu("&Help")
    # =====================================================
    # Nieuwe ETS2 Skin
    # =====================================================

    def new_skin(self):

        dialog = NewSkinDialog(self)

        if not dialog.exec():
            return

        truck = dialog.selected_truck()

        self.new_project(
            truck
        )

        self.set_status(
            f"Nieuw project: {truck.name}"
        )

        print("=" * 50)

        print("ETS2 PROJECT")

        print("=" * 50)

        print("Truck      :", truck.name)

        print("Merk       :", truck.manufacturer)

        print("Canvas     :", truck.canvas_width,
              "x",
              truck.canvas_height)

        print("Template   :", truck.uv_template)

        print("=" * 50)

    # =====================================================
    # Open Afbeelding
    # =====================================================

    def open_image(self):

        if self.canvas is None:
            return

        filename, _ = QFileDialog.getOpenFileName(

            self,

            "Open afbeelding",

            "",

            "Afbeeldingen (*.png *.jpg *.jpeg *.bmp *.dds)"

        )

        if not filename:
            return

        try:

            layer = self.canvas.load_image(
                filename
            )

            self.canvas.select_item(layer)
            self.refresh_ui()

            self.set_status(
                "Afbeelding geopend."
            )

        except Exception as e:

            self.set_status(
                str(e)
            )

    # =====================================================
    # Opslaan
    # =====================================================

    def save_project(self):

        self.set_status(
            "Opslaan komt binnenkort."
        )
    # =====================================================
    # Layout
    # =====================================================

    def create_layout(self):

        # -------------------------------------------------
        # Central Widget
        # -------------------------------------------------

        central = QWidget()

        self.setCentralWidget(
            central
        )

        main_layout = QHBoxLayout()

        main_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        main_layout.setSpacing(0)

        central.setLayout(
            main_layout
        )

        # -------------------------------------------------
        # Sidebar
        # -------------------------------------------------

        self.sidebar = Sidebar()

        self.sidebar.setFixedWidth(
            260
        )

        main_layout.addWidget(
            self.sidebar
        )

        # -------------------------------------------------
        # Midden
        # -------------------------------------------------

        center = QWidget()

        center_layout = QVBoxLayout()

        center_layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        center_layout.setSpacing(0)

        center.setLayout(
            center_layout
        )

        # -------------------------------------------------
        # Toolbar
        # -------------------------------------------------

        self.toolbar = ToolBar()

        self.toolbar.toolChanged.connect(
            self.tool_changed
        )
        self.toolbar.descriptionChanged.connect(
            lambda description: self.set_status(description or "Klaar")
        )

        center_layout.addWidget(
            self.toolbar
        )

        # -------------------------------------------------
        # Canvas
        # -------------------------------------------------

        self.canvas = Canvas(self.context)
        self.canvas.layerChanged.connect(lambda layer: self.refresh_layers())

        center_layout.addWidget(
            self.canvas,
            1,
        )

        main_layout.addWidget(
            center,
            1,
        )

        # -------------------------------------------------
        # Rechter Paneel
        # -------------------------------------------------

        right_panel = QWidget()

        right_panel.setFixedWidth(
            340
        )

        right_layout = QVBoxLayout()

        right_layout.setContentsMargins(
            8,
            8,
            8,
            8,
        )

        right_layout.setSpacing(
            8
        )

        right_panel.setLayout(
            right_layout
        )

        # -------------------------------------------------
        # Property Panel
        # -------------------------------------------------

        self.color_panel = ColorPanel(
            self.context.primary_color,
            self.context.secondary_color,
            self.context.brush_size,
        )
        self.color_panel.primaryChanged.connect(self.set_primary_color)
        self.color_panel.secondaryChanged.connect(self.set_secondary_color)
        self.color_panel.brushSizeChanged.connect(self.set_brush_size)
        right_layout.addWidget(self.color_panel)

        self.property_panel = PropertyPanel()

        right_layout.addWidget(
            self.property_panel
        )

        # -------------------------------------------------
        # Layer Panel
        # -------------------------------------------------

        self.layer_panel = LayerPanel()
        self.layer_panel.descriptionChanged.connect(
            lambda description: self.set_status(description or "Klaar")
        )

        right_layout.addWidget(
            self.layer_panel,
            1,
        )

        main_layout.addWidget(
            right_panel
        )

        # -------------------------------------------------
        # Signals
        # -------------------------------------------------

        if hasattr(
            self.canvas,
            "selection_manager",
        ):

            self.canvas.selection_manager.selectionChanged.connect(
                self.update_property_panel
            )

        if hasattr(
            self.layer_panel,
            "layerSelected",
        ):

            self.layer_panel.layerSelected.connect(
                self.select_layer_from_panel
            )

        self.layer_panel.visibilityChanged.connect(self.set_layer_visibility)
        self.layer_panel.addRequested.connect(self.open_image)
        self.layer_panel.deleteRequested.connect(self.delete_layer)
        self.layer_panel.duplicateRequested.connect(self.duplicate_layer)
        self.layer_panel.moveUpRequested.connect(self.move_layer_up)
        self.layer_panel.moveDownRequested.connect(self.move_layer_down)
    # =====================================================
    # Tool Changed
    # =====================================================

    def tool_changed(self, tool):

        if self.canvas is None:
            return

        # -----------------------------
        # Bestand
        # -----------------------------

        if tool == "open":

            self.open_image()

            return

        if tool == "save":

            self.save_project()

            return

        if tool == "ai":
            self.ai_dock.show()
            self.ai_dock.raise_()
            self.set_status("AI Builder geopend.")
            return

        if tool == "asset_browser":
            if self.asset_dock.isVisible():
                self.asset_dock.hide()
            else:
                self.asset_dock.show()
                self.asset_dock.raise_()
            return

        # -----------------------------
        # Editor Tools
        # -----------------------------

        self.canvas.tools.set_tool(
            tool
        )

        self.set_status(
            f"Gereedschap: {tool}"
        )

    # =====================================================
    # Property Panel
    # =====================================================

    def set_primary_color(self, color):
        self.context.primary_color = color

    def set_secondary_color(self, color):
        self.context.secondary_color = color

    def set_brush_size(self, size):
        self.context.brush_size = size

    def update_property_panel(self):

        if self.canvas is None:
            return

        if self.property_panel is None:
            return

        item = self.canvas.selected_item()

        self.property_panel.set_item(
            item
        )

    # =====================================================
    # Layer Panel
    # =====================================================

    def select_layer_from_panel(self, item):

        if item is None:
            return

        if self.canvas is None:
            return

        self.canvas.select_item(
            item
        )

        self.update_property_panel()
    # =====================================================
    # Refresh UI
    # =====================================================

    def refresh_ui(self):

        self.update_property_panel()

        self.refresh_layers()

        if self.canvas is not None:

            self.canvas.viewport.update()

    # =====================================================
    # Refresh Layer Panel
    # =====================================================

    def refresh_layers(self):

        if self.layer_panel is None:
            return

        if self.canvas is None:
            return

        if self.canvas.project is None:
            self.layer_panel.clear()
            return

        self.layer_panel.set_layers(
            self.canvas.project.layers.all(),
            self.canvas.selected_layer(),
        )

    def set_layer_visibility(self, layer, visible):
        layer.visible = visible
        self.canvas.refresh()
        self.refresh_layers()

    def delete_layer(self, layer):
        self.canvas.remove_layer(layer)
        self.refresh_ui()

    def duplicate_layer(self, layer):
        filename = getattr(layer, "filename", None)
        if not filename:
            return
        duplicate = self.canvas.load_image(filename)
        duplicate.name = f"{layer.name} kopie"
        duplicate.position = layer.position + type(layer.position)(12, 12)
        duplicate.rotation = layer.rotation
        duplicate.scale_x = layer.scale_x
        duplicate.scale_y = layer.scale_y
        duplicate.opacity = layer.opacity
        self.canvas.refresh()
        self.canvas.select_item(duplicate)
        self.refresh_ui()

    def move_layer_up(self, layer):
        self.canvas.project.layers.move_up(layer)
        self.canvas.refresh()
        self.canvas.select_item(layer)
        self.refresh_layers()

    def move_layer_down(self, layer):
        self.canvas.project.layers.move_down(layer)
        self.canvas.refresh()
        self.canvas.select_item(layer)
        self.refresh_layers()

    # =====================================================
    # Canvas Helpers
    # =====================================================

    def selected_item(self):

        if self.canvas is None:
            return None

        return self.canvas.selected_item()

    # -----------------------------------------------------

    def has_selection(self):

        return self.selected_item() is not None

    # -----------------------------------------------------

    def clear_selection(self):

        if self.canvas is None:
            return

        self.canvas.clear_selection()

        self.refresh_ui()
    # =====================================================
    # Nieuw Project
    # =====================================================

    def new_project(self, truck):

        if truck is None:
            return

        # -------------------------------------------------
        # Project resetten
        # -------------------------------------------------

        self.project.clear()

        self.project.set_truck(
            truck
        )

        project = self.context.project.create()
        project.name = self.project.name
        project.truck = truck.id
        project.template = truck.uv_template

        # -------------------------------------------------
        # Template Manager
        # -------------------------------------------------

        self.template_manager.load(
            truck
        )

        # -------------------------------------------------
        # Canvas leegmaken
        # -------------------------------------------------

        if self.canvas is not None:

            if hasattr(
                self.canvas,
                "clear_scene",
            ):

                self.canvas.clear_scene()

        # -------------------------------------------------
        # ETS2 Template laden
        # -------------------------------------------------

        if self.canvas is not None:

            success = self.canvas.load_template(
                truck
            )

            if success:

                self.set_status(
                    "Template geladen."
                )

            else:

                self.set_status(
                    "Template niet gevonden."
                )

        # -------------------------------------------------
        # Venstertitel vernieuwen
        # -------------------------------------------------

        self.update_window_title()

        # -------------------------------------------------
        # UI vernieuwen
        # -------------------------------------------------

        self.refresh_ui()

        # -------------------------------------------------
        # Klaar
        # -------------------------------------------------

        self.set_status(

            f"Nieuw project aangemaakt ({truck.name})"

        )

    def has_project(self):
        return self.project.truck is not None

    def current_project(self):
        return self.project if self.has_project() else None

    def current_truck(self):
        return self.project.truck if self.has_project() else None
    # =====================================================
    # Window Title
    # =====================================================

    def update_window_title(self):

        title = f"{self.brand.app_name} - {self.brand.version}"

        if self.has_project():

            truck = self.current_truck()

            project = self.current_project()

            project_name = project.name

            if project.modified:

                title += " *"

            title += (

                f" | "

                f"{project_name}"

                f" - "

                f"{truck.name}"

            )

        self.setWindowTitle(
            title
        )

    # =====================================================
    # Project Modified
    # =====================================================

    def mark_project_modified(self):

        if not self.has_project():
            return

        self.project.mark_modified()

        self.update_window_title()

    # -----------------------------------------------------

    def mark_project_saved(self):

        if not self.has_project():
            return

        self.project.mark_saved()

        self.update_window_title()

    # =====================================================
    # Refresh Project
    # =====================================================

    def refresh_project(self):

        self.refresh_ui()

        self.update_window_title()

    # =====================================================
    # Theme
    # =====================================================

    def apply_theme(self):
        stylesheet = self.brand.stylesheet()
        if stylesheet:
            self.setStyleSheet(stylesheet)
            return

        self.setStyleSheet("""

        QMainWindow{

            background:#1b1b1b;

        }

        QWidget{

            background:#232323;

            color:white;

            font-size:10pt;

        }

        QMenuBar{

            background:#2b2b2b;

        }

        QMenuBar::item{

            padding:6px 12px;

        }

        QMenu{

            background:#2b2b2b;

        }

        QStatusBar{

            background:#2b2b2b;

        }

        """)
    def undo(self):
        command = self.context.history.undo()
        if command:
            self.canvas.update_handles(); self.update_property_panel()
            self.set_status(f"Ongedaan gemaakt: {command.description}")

    def redo(self):
        command = self.context.history.redo()
        if command:
            self.canvas.update_handles(); self.update_property_panel()
            self.set_status(f"Opnieuw uitgevoerd: {command.description}")
