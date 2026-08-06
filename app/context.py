"""
========================================================
ETS2 AI Skin Studio V3

Application Context

Version : 3.0.0
========================================================
"""

from editor.project.project_manager import ProjectManager

from editor.managers.toolmanager import ToolManager
from editor.managers.historymanager import HistoryManager
from editor.managers.selectionmanager import SelectionManager
from editor.managers.layermanager import LayerManager
from editor.managers.transformmanager import TransformManager
from editor.managers.clipboardmanager import ClipboardManager
from editor.core.canvas_settings import CanvasSettings
from PySide6.QtGui import QColor
from pathlib import Path

from app.services.vehicle_selection import VehicleSelectionService
from ets2.database.repository import TemplateRepository
from editor.engine.export_engine import ExportEngine
from assets.scanner.cache import ScanCache
from assets.scanner.database_writer import DatabaseWriter
from assets.scanner.scanner import AssetScanner
from assets.scanner.service import AssetImportService
from app.services.editor_workflow import EditorWorkflowService
from assets.catalog_service import AssetCatalogService
from editor.engine.save_service import ProjectSaveService
from app.settings import ApplicationSettings
from integrations.scs.packer import SCSPackerAdapter
from validation.game_validation import GameValidationService
from editor.engine.scs_exporter import SCSExporter
from integrations.steam.discovery import SteamGameDiscovery
from app.services.game_connection import GameConnectionService
from assets.template_library import TemplateLibraryService
from assets.providers import CarsmaniacTemplatePackProvider, PaintJobPackerProvider
from assets.builtin import BuiltinTemplateIntegration, BuiltinTemplateResources


class AppContext:

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self, project_root: Path | None = None, catalog: TemplateRepository | None = None):

        # Project

        self.project = ProjectManager()
        self.project_root = (project_root or Path(__file__).resolve().parents[1]).resolve()
        self.settings = ApplicationSettings()
        self.scs_packer = SCSPackerAdapter(
            self.settings.get("scs_packer_path"), self.project_root
        )
        self.catalog = catalog or TemplateRepository(
            extension_dirs=(self.project_root / "asset_packs",)
        )
        self.builtin_templates = BuiltinTemplateResources()
        self.builtin_template_status = BuiltinTemplateIntegration(
            self.builtin_templates, self.catalog, self.settings.directory / "builtin-catalog"
        ).materialize()
        if self.builtin_templates.available:
            self.catalog.add_extension_directory(self.settings.directory / "builtin-catalog")
        self.vehicle_selection = VehicleSelectionService(
            self.catalog, self.project, self.project_root
        )
        self.editor_workflow = EditorWorkflowService(
            self.project, self.vehicle_selection
        )
        self.asset_catalog = AssetCatalogService(self.catalog, self.project_root)
        self.template_libraries = TemplateLibraryService(
            self.settings, self.catalog,
            self.project_root / "asset_packs" / "template_libraries",
        )
        self.save_service = ProjectSaveService(
            self.project, exporter=SCSExporter(self.scs_packer), settings=self.settings
        )
        self.game_validation = GameValidationService(
            self.save_service, self.settings
        )
        self.asset_import = AssetImportService(
            AssetScanner(),
            ScanCache(self.project_root / ".cache" / "asset_scanner"),
            DatabaseWriter(),
            self.scs_packer,
        )
        self.game_connections = GameConnectionService(
            self.settings, SteamGameDiscovery(), self.asset_import,
            self.project_root / "generated_databases",
        )
        self.paintjob_packer_provider = PaintJobPackerProvider(
            self.settings, self.asset_import, self.project_root / "asset_packs" / "paintjob_packer"
        )
        self.carsmaniac_template_provider = CarsmaniacTemplatePackProvider(
            self.settings, self.catalog, self.template_libraries,
            self.project_root / "asset_packs" / "carsmaniac_templates",
        )

        # Managers

        self.layers = LayerManager()

        self.selection = SelectionManager()

        self.history = HistoryManager()

        self.transform = TransformManager(self.history)

        self.clipboard = ClipboardManager(self.selection, self.history)

        self.tools = ToolManager(self)
        self.canvas_settings = CanvasSettings()

        # Future

        self.ai = None

        self.export = ExportEngine()

        self.render = None

        self.branding = None

        self.primary_color = QColor("#000000")
        self.secondary_color = QColor("#ffffff")
        self.brush_size = 12
        self.brush_pressure_enabled = True
