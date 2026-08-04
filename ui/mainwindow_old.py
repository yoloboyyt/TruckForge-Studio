from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QStatusBar,
    QFileDialog,
)

from editor.core.canvas import Canvas

from ui.sidebar import Sidebar
from ui.toolbar import ToolBar
from ui.propertypanel import PropertyPanel
from ui.layerpanel import LayerPanel


class MainWindow(QMainWindow):

    def test123(self):
        print("TEST123")
    
    APP_NAME = "ETS2 AI Skin Studio"
    VERSION = "0.3 Alpha"

    def __init__(self):
        super().__init__()

        self.setWindowTitle(f"{self.APP_NAME} - {self.VERSION}")

        self.resize(1800, 1000)
        self.setMinimumSize(1400, 850)

        self.canvas = None
        self.sidebar = None
        self.toolbar = None
        self.property_panel = None
        self.layer_panel = None
        self.status = None

        self.build_ui()

        self.apply_theme()

    # =====================================================
    # BUILD UI
    # =====================================================

    def build_ui(self):

        self.create_menu()

        self.create_statusbar()

        self.create_layout()

    # =====================================================
    # MENU
    # =====================================================

    def create_menu(self):

        menu = self.menuBar()

        # -----------------------------
        # Bestand
        # -----------------------------

        file_menu = menu.addMenu("&Bestand")

        open_action = QAction("Open afbeelding...", self)
        open_action.triggered.connect(self.open_image)

        save_action = QAction("Opslaan", self)
        save_action.triggered.connect(
            lambda: self.set_status("Opslaan komt binnenkort.")
        )

        exit_action = QAction("Afsluiten", self)
        exit_action.triggered.connect(self.close)

        file_menu.addAction(open_action)
        file_menu.addAction(save_action)
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

        # -----------------------------
        # Overige menu's
        # -----------------------------

        menu.addMenu("&Bewerken")
        menu.addMenu("&AI")
        menu.addMenu("&Export")
        menu.addMenu("&Instellingen")
        menu.addMenu("&Help")

    # =====================================================
    # STATUSBAR
    # =====================================================

    def create_statusbar(self):

        self.status = QStatusBar()

        self.status.showMessage("Klaar")

        self.setStatusBar(self.status)
    # =====================================================
    # LAYOUT
    # =====================================================

    def create_layout(self):

        # -----------------------------
        # Central Widget
        # -----------------------------

        central = QWidget()

        self.setCentralWidget(central)

        main_layout = QHBoxLayout()

        main_layout.setContentsMargins(0, 0, 0, 0)

        main_layout.setSpacing(0)

        central.setLayout(main_layout)

        # -----------------------------
        # Sidebar
        # -----------------------------

        self.sidebar = Sidebar()

        self.sidebar.setFixedWidth(260)

        main_layout.addWidget(self.sidebar)

        # -----------------------------
        # Center
        # -----------------------------

        center = QWidget()

        center_layout = QVBoxLayout()

        center_layout.setContentsMargins(0, 0, 0, 0)

        center_layout.setSpacing(0)

        center.setLayout(center_layout)

        # -----------------------------
        # Toolbar
        # -----------------------------

        self.toolbar = ToolBar()

        self.toolbar.toolChanged.connect(
            self.tool_changed
        )

        center_layout.addWidget(self.toolbar)

        # -----------------------------
        # Canvas
        # -----------------------------

        self.canvas = Canvas()

        center_layout.addWidget(
            self.canvas,
            1
        )

        main_layout.addWidget(
            center,
            1
        )

        # -----------------------------
        # Right Panel
        # -----------------------------

        right_panel = QWidget()

        right_panel.setFixedWidth(340)

        right_layout = QVBoxLayout()

        right_layout.setContentsMargins(8, 8, 8, 8)

        right_layout.setSpacing(8)

        right_panel.setLayout(right_layout)

        # -----------------------------
        # Property Panel
        # -----------------------------

        self.property_panel = PropertyPanel()

        right_layout.addWidget(
            self.property_panel
        )

        # -----------------------------
        # Layer Panel
        # -----------------------------

        self.layer_panel = LayerPanel()

        right_layout.addWidget(
            self.layer_panel,
            1
        )

        main_layout.addWidget(right_panel)

        # -----------------------------
        # Signals
        # -----------------------------

        if hasattr(self.canvas, "selection_manager"):

            self.canvas.selection_manager.selectionChanged.connect(
                self.update_property_panel
            )

        if hasattr(self.layer_panel, "layerSelected"):

            self.layer_panel.layerSelected.connect(
                self.select_layer_from_panel
            )
    # =====================================================
    # FILE
    # =====================================================

    def open_image(self):

        if self.canvas is None:
            return

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Open afbeelding",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.dds)"
        )

        if not filename:
            return

        try:

            self.canvas.load_image(filename)

            self.set_status(
                f"Afbeelding geladen: {filename.split('/')[-1]}"
            )

        except Exception as e:

            self.set_status(
                f"Fout: {e}"
            )

    # =====================================================
    # STATUS
    # =====================================================

    def set_status(self, message):

        if self.status is not None:

            self.status.showMessage(message)

    # =====================================================
    # PROPERTY PANEL
    # =====================================================

    def update_property_panel(self):

        if self.canvas is None:
            return

        if self.property_panel is None:
            return

        item = self.canvas.selected_item()

        self.property_panel.set_item(item)

    # =====================================================
    # LAYER PANEL
    # =====================================================

    def select_layer_from_panel(self, item):

        if item is None:
            return

        if self.canvas is None:
            return

        self.canvas.select_item(item)

    # =====================================================
    # TOOLS
    # =====================================================

    def tool_changed(self, tool):

        print("TOOL:", tool)

        if tool == "open":
            self.open_image()
            return

        if tool == "save":
            return

        if tool == "ai":
            return

        print("Canvas id :", id(self.canvas))
        print("Tools id  :", id(self.canvas.tools))
        print("Setting tool:", tool)

        self.canvas.tools.set_tool(tool)

        print("After:", self.canvas.tools.current_tool())
        
    # =====================================================
    # THEME
    # =====================================================

    def apply_theme(self):

        self.setStyleSheet("""

        /* ==========================
           Main Window
        ========================== */

        QMainWindow{

            background:#202123;

        }

        QWidget{

            background:#202123;

            color:white;

            font-size:11pt;

        }

        /* ==========================
           Sidebar
        ========================== */

        #Sidebar{

            background:#171717;

            border-right:1px solid #303030;

        }

        QLabel#SidebarTitle{

            font-size:20px;

            font-weight:bold;

            color:white;

        }

        QLabel#SidebarVersion{

            color:#888;

            font-size:10pt;

        }

        /* ==========================
           Toolbar
        ========================== */

        #TopToolBar{

            background:#171717;

            border-bottom:1px solid #303030;

        }

        QLabel#ToolbarTitle{

            font-weight:bold;

            color:white;

        }

        /* ==========================
           Panels
        ========================== */

        #PropertyPanel{

            background:#1C1C1C;

            border-left:1px solid #303030;

        }

        #LayerPanel{

            background:#1C1C1C;

            border-top:1px solid #303030;

        }

        /* ==========================
           Inputs
        ========================== */

        QListWidget{

            background:#262626;

            border:none;

            outline:none;

        }

        QListWidget::item{

            padding:6px;

            border-radius:4px;

        }

        QListWidget::item:selected{

            background:#10A37F;

        }

        QListWidget::item:hover{

            background:#353535;

        }

        QLineEdit{

            background:#2A2A2A;

            border:1px solid #404040;

            border-radius:6px;

            padding:6px;

            color:white;

        }

        QPushButton{

            background:#2A2A2A;

            border:none;

            border-radius:6px;

            padding:6px;

            color:white;

        }

        QPushButton:hover{

            background:#404040;

        }

        QPushButton:pressed{

            background:#10A37F;

        }

        QStatusBar{

            background:#171717;

            color:#CCCCCC;

        }

        QMenuBar{

            background:#202123;

            color:white;

        }

        QMenu{

            background:#202123;

            color:white;

        }

        """)

    # =====================================================
    # EVENTS
    # =====================================================

    def closeEvent(self, event):

        self.set_status(
            "Bedankt voor het gebruiken van ETS2 AI Skin Studio ❤️"
        )

        event.accept()

    # =====================================================
    # STARTUP
    # =====================================================

    def showEvent(self, event):

        super().showEvent(event)

        self.set_status(
            f"{self.APP_NAME} {self.VERSION} gereed."
        )
