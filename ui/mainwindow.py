from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QDesktopServices

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFileDialog,
    QHBoxLayout,
    QVBoxLayout,
    QStatusBar,
    QDockWidget,
    QStackedWidget,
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
from ui.importwizard import ImportWizard
from assets.scanner.models import ImportSource
from ui.assetmanager import AssetManagerDialog
from ui.exportsettings import ExportSettingsDialog
from app.version import VERSION_INFO
from PySide6.QtWidgets import QMessageBox
from app.diagnostics import diagnostic_report
from app.developer_diagnostics import DeveloperDiagnosticsService, diagnostics as debug_diagnostics
from ui.gametestwizard import GameTestWizard
from ui.validationmatrix import ValidationMatrixDialog
from ui.errordialog import UserErrorDialog
from ui.dashboard import Dashboard
from ui.gameconnection import GameConnectionWizard
from ui.steamhelp import SteamHelpDialog
from ui.credits import CreditsDialog
from ui.studio_shell import StudioShell
from ui.design_system import studio_stylesheet
from ui.statusbar import StudioStatusBar
from assets.builtin.indexer import ATTRIBUTION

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
            f"{self.brand.app_name} {self.brand.release_version} — Build {self.brand.build}"
        )
        
        self.setWindowIcon(
            self.brand.icon()
        )

        self.resize(
            1800,
            1000,
        )

        self.setMinimumSize(
            1100,
            700,
        )

        self.template_loader = TemplateLoader()
        self.ai_manager = AIManager()

        # -------------------------------------------------
        # Core
        # -------------------------------------------------

        self.context = AppContext()
        self.project = Project()
        self.active_game = None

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
        self.start_empty_document()
        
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

    def start_empty_document(self):
        """Open directly in a normal, editable untitled document."""
        self.workspace_stack.setCurrentWidget(self.canvas)
        project = self.context.project.create()
        project.metadata["canvas_size"] = [1024, 1024]
        self.new_layer()
        self.context.history.clear()
        project.modified = False
        self.canvas.fit_project()
        self.set_status("Klaar — sleep een afbeelding naar het canvas of begin met tekenen.")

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
        self.asset_browser = AssetBrowser(
            self.context.catalog, self.context.project_root, self.context.settings
        )
        self.asset_browser.vehicleActivated.connect(self.select_catalog_vehicle)
        self.asset_browser.importRequested.connect(self.open_import_wizard)
        self.asset_browser.templateLibraryRequested.connect(self.add_template_library)
        self.asset_browser.carsmaniacRequested.connect(self.add_carsmaniac_template_pack)
        self.asset_browser.paintJobPackerRequested.connect(self.add_paintjob_packer)
        self.asset_browser.looseTemplateRequested.connect(self.import_loose_template)
        self.asset_browser.assetManagerRequested.connect(self.open_asset_manager)
        self.asset_browser.rescanRequested.connect(self.rescan_assets)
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
        try:
            result = self.context.editor_workflow.select_vehicle(vehicle_id)
            self.canvas.set_project(result.project)
            self.workspace_stack.setCurrentWidget(self.canvas)
            self.toolbar.set_game(result.selection.vehicle.game.upper())
            self.canvas.fit_project()
            self.canvas.select_item(result.background)
            self.ai_panel.select_template(vehicle_id)
            self.refresh_ui()
            self.update_window_title()
            kind = result.selection.vehicle.kind.lower()
            DeveloperDiagnosticsService.log(
                "GAME", "Trailer geselecteerd" if kind == "trailer" else "Truck geselecteerd",
                vehicle=result.selection.vehicle.id,
            )
            DeveloperDiagnosticsService.log(
                "ASSETS", "Template geladen", template=result.selection.vehicle.uv_template
            )
            self.set_status(f"{result.selection.vehicle.name}: canvas klaar om te ontwerpen.")
        except Exception as error:
            DeveloperDiagnosticsService.log("EXCEPTIONS", "Voertuig selecteren mislukt", error=error)
            self.set_status(str(error))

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
            project = self.context.project.current or self.context.project.create()
            self.context.editor_workflow.center_layer(layer, project)
            self.canvas.add_layer(layer)
            self.canvas.select_item(layer)
            self.ai_panel.show_result(result.image)
            self.refresh_ui()
            self.set_status("AI-laag gegenereerd.")
        except Exception as error:
            DeveloperDiagnosticsService.log("EXCEPTIONS", "AI-generatie mislukt", error=error)
            self.ai_panel.show_error(str(error))
            self.set_status(f"AI-fout: {error}")
        
    # =====================================================
    # Statusbar
    # =====================================================

    def create_statusbar(self):
        self.status = StudioStatusBar(self)
        screen = self.screen()
        if screen is not None:
            self.status.set_dpi(screen.logicalDotsPerInch())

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
        file_menu = menu_bar.addMenu("&Bestand")

        self.action_new_skin = self._menu_action(file_menu, "Nieuw project...", "Ctrl+N", self.new_skin, "Maak een nieuw ETS2- of ATS-paintjobproject.")
        self.action_open_project = self._menu_action(file_menu, "Project openen...", "Ctrl+O", self.open_project, "Open een bestaand Skin Studio-project.")
        self.recent_menu = file_menu.addMenu("Recente projecten")
        self.recent_menu.setEnabled(False)
        file_menu.addSeparator()
        self.action_save = self._menu_action(file_menu, "Opslaan", "Ctrl+S", self.save_project, "Sla het huidige project op.")
        self.action_save_as = self._menu_action(file_menu, "Opslaan als...", "Ctrl+Shift+S", self.save_project_as, "Sla het project onder een andere naam op.")

        import_menu = file_menu.addMenu("Importeren")
        self._menu_action(import_menu, "ETS2-assets...", None, lambda: self.open_import_wizard(ImportSource.ETS2), "Scan een ETS2-installatie of uitgepakte assets.")
        self._menu_action(import_menu, "ATS-assets...", None, lambda: self.open_import_wizard(ImportSource.ATS), "Scan een ATS-installatie of uitgepakte assets.")
        self._menu_action(import_menu, "Paint Job Packer-project...", None, lambda: self.open_import_wizard(ImportSource.PAINT_JOB_PACKER), "Importeer een Paint Job Packer-project.")
        import_menu.addSeparator()
        self._menu_action(import_menu, "Afbeelding als laag...", "Ctrl+I", self.open_image, "Importeer een afbeelding in de laagstapel.")

        export_menu = file_menu.addMenu("Exporteren")
        self._menu_action(export_menu, "ETS2 .scs-mod...", None, self.export_project, "Exporteer het project als ETS2-mod.")
        self._menu_action(export_menu, "ATS .scs-mod...", None, self.export_project, "Exporteer het project als ATS-mod.")
        export_menu.addSeparator()
        self._menu_action(export_menu, "Afbeelding...", "Ctrl+Alt+S", self.export_image, "Exporteer als DDS, PNG of JPG.")
        self._menu_action(export_menu, "Test mod...", "Ctrl+F5", self.test_mod,
                          "Installeer de mod en controleer game.log.txt.")
        self._menu_action(export_menu, "Validatiematrix...", None, self.show_validation_matrix,
                          "Toon alle handmatige gamevalidatierecords.")

        file_menu.addSeparator()
        self._menu_action(file_menu, "Projectinstellingen...", None, self.project_settings, "Wijzig voertuig-, canvas- en exportinstellingen.")
        self._menu_action(file_menu, "Voorkeuren...", None, self.preferences, "Wijzig algemene editorvoorkeuren.")
        file_menu.addSeparator()
        self.action_exit = self._menu_action(file_menu, "Afsluiten", "Alt+F4", self.close, "Sluit TruckForge Studio.")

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
        edit_menu.addSeparator()
        self.action_copy = self._menu_action(
            edit_menu, "Kopiëren", "Ctrl+C", self.copy_layers,
            "Kopieer de geselecteerde lagen naar het interne objectclipboard.",
        )
        self.action_cut = self._menu_action(
            edit_menu, "Knippen", "Ctrl+X", self.cut_layers,
            "Knip de geselecteerde lagen als één ongedaan te maken actie.",
        )
        self.action_paste = self._menu_action(
            edit_menu, "Plakken", "Ctrl+V", self.paste_layers,
            "Plak het objectclipboard als nieuwe geselecteerde lagen.",
        )
        self.action_paste_in_place = self._menu_action(
            edit_menu, "Op oorspronkelijke positie plakken", "Ctrl+Shift+V",
            self.paste_layers_in_place,
            "Plak lagen zonder positie-offset.",
        )
        self.action_duplicate = self._menu_action(
            edit_menu, "Dupliceren", "Ctrl+D", self.duplicate_selected_layers,
            "Dupliceer alle geselecteerde lagen als één actie.",
        )
        self.action_delete = self._menu_action(
            edit_menu, "Verwijderen", "Delete", self.delete_selected_layers,
            "Verwijder alle geselecteerde lagen als één actie.",
        )

        settings_menu = menu_bar.addMenu("&Instellingen")
        self._menu_action(
            settings_menu, "Asset Manager...", None, self.open_asset_manager,
            "Bekijk en beheer geïnstalleerde ETS2-, ATS-, template- en paintjobassets.",
        )
        self._menu_action(
            settings_menu, "Voorkeuren...", None, self.preferences,
            "Wijzig algemene editorvoorkeuren.",
        )
        self._menu_action(settings_menu, "Paden en back-ups...", None, self.open_setup,
                          "Wijzig game-, mod-, packer-, project- en back-uppaden.")
        game_assets_menu = settings_menu.addMenu("Game & Assets")
        self._menu_action(game_assets_menu, "Gamemappen...", None, self.open_game_connection,
                          "Koppel en valideer ETS2- en ATS-installatiemappen.")
        self._menu_action(game_assets_menu, "Hoe vind ik mijn gamemap via Steam?", None, self.show_steam_help,
                          "Toon stapsgewijze Steam-uitleg.")
        self._menu_action(game_assets_menu, "Templatebibliotheken...", None, self.add_template_library,
                          "Koppel een map met echte UV-templates.")
        self._menu_action(game_assets_menu, "Opnieuw scannen", None, self.rescan_assets,
                          "Scan gekoppelde game-assets en templates opnieuw.")

        menu_bar.addMenu("&AI")

        menu_bar.addMenu("&Export")

        help_menu = menu_bar.addMenu("&Help")
        if DeveloperDiagnosticsService.rc_mode_enabled():
            self._create_developer_menu(help_menu)
        help_menu.addSeparator()
        self._menu_action(help_menu, "Credits", None, lambda: CreditsDialog(self).exec(),
                          "Credits en derde-partij-attributie")
        self._menu_action(help_menu, "Over TruckForge Studio", None, self.show_about,
                          "Toon product-, versie- en buildinformatie.")
        self._menu_action(help_menu, "Diagnostiek", None, self.show_diagnostics,
                          "Toon versie-, build-, packer- en migratiestatus.")

    def _create_developer_menu(self, help_menu):
        developer_menu = help_menu.addMenu("Developer")
        logs_menu = developer_menu.addMenu("Logs")
        self._menu_action(logs_menu, "Open Session Logs", None, self.open_log_directory,
                          "Open de tijdelijke RC-logmap.")
        self._menu_action(logs_menu, "Open Crash Logs", None, self.open_crash_reports,
                          "Open de map met crashrapporten.")
        self._menu_action(logs_menu, "Open Diagnostics", None,
                          self.open_diagnostics_directory, "Open diagnostische rapporten.")
        logs_menu.addSeparator()
        self._menu_action(logs_menu, "Archive Current Session", None,
                          self.archive_current_session, "Archiveer de huidige testsessie veilig.")
        self._menu_action(logs_menu, "Start New Test Session", None,
                          self.start_new_test_session, "Archiveer en start een nieuwe testsessie.")
        self._menu_action(logs_menu, "Clear Session Logs", None,
                          self.clear_session_logs, "Archiveer alle sessielogs.")
        self._menu_action(logs_menu, "Clear Crash Logs", None,
                          self.clear_crash_logs, "Archiveer alle crashlogs.")
        self._menu_action(logs_menu, "Clear Diagnostics", None,
                          self.clear_diagnostics, "Archiveer diagnostische rapporten.")
        self._menu_action(logs_menu, "Clear All RC Logs", None,
                          self.clear_all_rc_logs, "Archiveer alle RC-logs en rapporten.")
        logs_menu.addSeparator()
        self._menu_action(logs_menu, "Permanently delete archived logs", None,
                          self.permanently_delete_archived_logs,
                          "Verwijder gearchiveerde logs definitief na bevestiging.")
        self._menu_action(developer_menu, "Open Development Folder", None,
                          self.open_development_directory,
                          "Open de gegenereerde RC-ontwikkeldocumentatie.")
        self._menu_action(developer_menu, "Export Diagnostics ZIP", None,
                          self.export_diagnostic_report,
                          "Maak een ZIP met logs, crashlogs en systeeminformatie.")
        developer_menu.addSeparator()
        self._menu_action(developer_menu, "RC Status", None, self.show_rc_status,
                          "Open de actuele RC-status.")
        self._menu_action(developer_menu, "Open Bugs", None, self.show_open_bugs,
                          "Open het centrale bugregister.")
        self._menu_action(developer_menu, "Performance", None, self.show_performance,
                          "Open de geregistreerde performance-informatie.")
        self._menu_action(developer_menu, "Build Information", None,
                          self.show_build_information, "Toon build- en runtime-informatie.")
        self._menu_action(developer_menu, "Git Information", None,
                          self.show_git_information, "Toon actuele Git-informatie.")
        debug = debug_diagnostics()
        self.action_debug_logging = QAction("Debug Logging Aan/Uit", self)
        self.action_debug_logging.setCheckable(True)
        self.action_debug_logging.setChecked(debug.enabled if debug else False)
        self.action_debug_logging.setEnabled(debug.rc_mode if debug else False)
        self.action_debug_logging.triggered.connect(self.toggle_debug_logging)
        developer_menu.addSeparator()
        developer_menu.addAction(self.action_debug_logging)

    def _menu_action(self, menu, text, shortcut, callback, description):
        action = QAction(text, self)
        if shortcut:
            action.setShortcut(shortcut)
        action.setStatusTip(description)
        action.setToolTip(description + (f" Sneltoets: {shortcut}" if shortcut else ""))
        action.triggered.connect(callback)
        menu.addAction(action)
        return action

    def open_import_wizard(self, source=None):
        DeveloperDiagnosticsService.log("PROJECT", "Import", source=getattr(source, "value", source))
        output = self.context.project_root / "generated_databases"
        wizard = ImportWizard(self.context.asset_import, output, self, source)
        wizard.importCompleted.connect(self.assets_imported)
        wizard.exec()

    def assets_imported(self, outcome):
        output = next(iter(outcome.databases.values())).parent
        self.context.catalog.add_extension_directory(output)
        self.asset_browser.refresh()
        self.ai_panel.refresh_templates()
        if hasattr(self, "asset_manager"):
            self.asset_manager.refresh()
        result = outcome.result
        DeveloperDiagnosticsService.log("ASSETS", "Offline assets geladen", trucks=result.truck_count,
                     trailers=result.trailer_count, templates=len(result.templates))
        self.set_status(f"Import voltooid: {result.truck_count} trucks, {result.trailer_count} trailers en {len(result.templates)} templates.")

    def open_asset_manager(self):
        self.asset_manager = AssetManagerDialog(
            self.context.asset_catalog, self.context.settings,
            self.context.scs_packer, self, self.context,
        )
        self.asset_manager.importRequested.connect(self.open_import_wizard)
        self.asset_manager.scanRequested.connect(self.asset_manager_scan)
        self.asset_manager.paintJobPackerRequested.connect(self.add_paintjob_packer)
        self.asset_manager.carsmaniacRequested.connect(self.add_carsmaniac_template_pack)
        self.asset_manager.exec()

    def asset_manager_scan(self, action):
        if action == "cache":
            removed = self.context.asset_import.cache.clear()
            self.set_status(f"Assetcache vernieuwd: {removed} cachebestanden verwijderd.")
        elif action == "external_sources":
            pjp = self.context.paintjob_packer_provider.check_for_changes()
            packs = self.context.carsmaniac_template_provider.check_for_changes()
            self.context.catalog.reload(); self.asset_browser.refresh(); self.dashboard.refresh()
            self.set_status(f"Externe bronnen bijgewerkt: {1 if pjp else 0} PJP, {len(packs)} templatepacks.")
        elif action in ("templates", "previews", "links"):
            reports = self.context.template_libraries.scan_all(force=action != "previews")
            linked = sum(len(report.linked) for report in reports)
            self.asset_browser.refresh(); self.dashboard.refresh()
            self.set_status(f"Templatescan voltooid: {linked} koppelingen.")
        else:
            self.rescan_assets()

    def open_project(self):
        DeveloperDiagnosticsService.log("PROJECT", "Project geopend aangevraagd")
        self.set_status("Project openen wordt in de project-serializerstap toegevoegd.")

    def save_project_as(self):
        DeveloperDiagnosticsService.log("PROJECT", "Opslaan als")
        self.save_project()

    def export_project(self):
        DeveloperDiagnosticsService.log("PROJECT", "Export")
        self.save_project()

    def export_image(self):
        DeveloperDiagnosticsService.log("PROJECT", "Export", type="image")
        self.set_status("Afbeeldingsexport wordt via de ExportEngine voorbereid.")

    def test_mod(self):
        GameTestWizard(self.context, self).exec()

    def show_validation_matrix(self):
        ValidationMatrixDialog(self.context.game_validation, self).exec()

    def project_settings(self):
        project = self.context.project.current
        if project is None:
            self.set_status("Selecteer eerst een truck of trailer.")
            return
        ExportSettingsDialog(project, self).exec()

    def preferences(self):
        self.set_status("Voorkeuren zijn nog niet beschikbaar.")

    def open_setup(self):
        self.open_game_connection()

    def set_active_game(self, game):
        self.active_game = game
        if game:
            DeveloperDiagnosticsService.log("GAME", f"{game} geselecteerd")
        if hasattr(self, "asset_browser"):
            self.asset_browser.set_game(game)
            if not game:
                self.asset_dock.hide()
        self.set_status(f"Game geselecteerd: {game}" if game else "Selecteer ETS2 of ATS.")

    def open_game_connection(self):
        wizard = GameConnectionWizard(self.context, self)
        if wizard.exec():
            for game in ("ETS2", "ATS"):
                connection = self.context.game_connections.linked(game)
                if connection and connection.valid:
                    self.toolbar.set_game(game)
                    break
            self.dashboard.refresh()

    def show_steam_help(self):
        SteamHelpDialog(self.context.game_connections.discovery, self).exec()

    def add_template_library(self):
        directory = QFileDialog.getExistingDirectory(self, "Templatebibliotheek koppelen")
        if not directory:
            return
        try:
            report = self.context.template_libraries.add_library(directory)
            self.asset_browser.refresh()
            self.ai_panel.refresh_templates()
            self.dashboard.refresh()
            self.set_status(
                f"Templatescan: {report.examined} onderzocht, {len(report.linked)} gekoppeld, "
                f"{len(report.pending)} vereist bevestiging."
            )
        except Exception as error:
            DeveloperDiagnosticsService.log("EXCEPTIONS", "Templatebibliotheek koppelen mislukt", error=error)
            UserErrorDialog("Templatebibliotheek koppelen mislukt", error,
                            diagnostic_report(self.context), Path(directory), self).exec()

    def add_carsmaniac_template_pack(self):
        choice = QMessageBox(self)
        choice.setWindowTitle("Carsmaniac Template Pack koppelen")
        choice.setText("Kies een lokale templatemap of een reeds gedownload ZIP-archief. Er wordt niets automatisch gedownload.")
        folder = choice.addButton("Templatemap", QMessageBox.ButtonRole.AcceptRole)
        archive = choice.addButton("ZIP importeren", QMessageBox.ButtonRole.ActionRole)
        choice.addButton(QMessageBox.StandardButton.Cancel); choice.exec()
        if choice.clickedButton() == folder:
            source = QFileDialog.getExistingDirectory(self, "Carsmaniac Template Pack")
            operation = self.context.carsmaniac_template_provider.connect
        elif choice.clickedButton() == archive:
            source = QFileDialog.getOpenFileName(self, "Carsmaniac Template Pack", "", "ZIP (*.zip)")[0]
            operation = self.context.carsmaniac_template_provider.import_zip
        else: return
        if not source: return
        try:
            report = operation(source); self.context.catalog.reload(); self.asset_browser.refresh(); self.dashboard.refresh()
            self.set_status(f"Carsmaniac: {report.templates} templates, {len(report.exact)} exact, {len(report.confirmation_required)} bevestiging vereist, {len(report.duplicates)} duplicaten.")
        except Exception as error:
            DeveloperDiagnosticsService.log("EXCEPTIONS", "Template Pack importeren mislukt", error=error)
            UserErrorDialog("Template Pack importeren mislukt", error, diagnostic_report(self.context), Path(source).parent, self).exec()

    def add_paintjob_packer(self):
        choice = QMessageBox(self); choice.setWindowTitle("Paint Job Packer koppelen")
        choice.setText("Koppel alleen lokale brondata. Voertuigdefinities zijn geen UV-templates.")
        folder = choice.addButton("Lokale map", QMessageBox.ButtonRole.AcceptRole)
        archive = choice.addButton("Repository-ZIP", QMessageBox.ButtonRole.ActionRole)
        search = choice.addButton("Installatie zoeken", QMessageBox.ButtonRole.ActionRole)
        github = choice.addButton("GitHub-bron bekijken", QMessageBox.ButtonRole.HelpRole)
        choice.addButton(QMessageBox.StandardButton.Cancel); choice.exec(); clicked = choice.clickedButton()
        if clicked == github:
            QDesktopServices.openUrl(QUrl(self.context.paintjob_packer_provider.REPOSITORY_URL)); return
        if clicked == folder:
            source=QFileDialog.getExistingDirectory(self,"Paint Job Packer-map"); operation=self.context.paintjob_packer_provider.connect
        elif clicked == archive:
            source=QFileDialog.getOpenFileName(self,"Paint Job Packer repository-ZIP","","ZIP (*.zip)")[0]; operation=self.context.paintjob_packer_provider.import_zip
        elif clicked == search:
            found=self.context.paintjob_packer_provider.find_existing(); source=str(found[0]) if found else ""; operation=self.context.paintjob_packer_provider.connect
            if not source: self.set_status("Geen bestaande Paint Job Packer-installatie gevonden."); return
        else: return
        if not source:return
        try:
            report=operation(source); self.context.catalog.add_extension_directory(self.context.paintjob_packer_provider.output_root / "database"); self.asset_browser.refresh(); self.dashboard.refresh()
            self.set_status(f"Paint Job Packer: {report.vehicles} voertuigen, {report.paintjobs} paintjobs; bronvermelding opgeslagen.")
        except Exception as error:
            DeveloperDiagnosticsService.log("EXCEPTIONS", "Paint Job Packer koppelen mislukt", error=error)
            UserErrorDialog("Paint Job Packer koppelen mislukt",error,diagnostic_report(self.context),Path(source).parent,self).exec()

    def import_loose_template(self, vehicle_id):
        filename, _ = QFileDialog.getOpenFileName(
            self, "Losse template importeren", "", "UV-templates (*.png *.dds)"
        )
        if not filename:
            return
        try:
            self.context.template_libraries.link_template(vehicle_id, filename)
            self.asset_browser.refresh()
            self.set_status(f"Template handmatig gekoppeld aan {vehicle_id}.")
        except Exception as error:
            DeveloperDiagnosticsService.log("EXCEPTIONS", "Template koppelen mislukt", error=error)
            UserErrorDialog("Template koppelen mislukt", error,
                            diagnostic_report(self.context), Path(filename).parent, self).exec()

    def rescan_assets(self):
        if not self.active_game:
            self.set_status("Selecteer eerst ETS2 of ATS.")
            return
        connection = self.context.game_connections.linked(self.active_game)
        if not connection or not connection.valid:
            self.open_game_connection()
            return
        wizard = ImportWizard(
            self.context.asset_import,
            self.context.project_root / "generated_databases",
            self,
            ImportSource.ETS2 if self.active_game == "ETS2" else ImportSource.ATS,
        )
        wizard.location_page.path.setText(str(connection.path))
        wizard.importCompleted.connect(self.assets_imported)
        wizard.exec()
        for report in self.context.template_libraries.scan_all(force=True):
            self.set_status(
                f"Herindexering voltooid: {report.examined} templates, "
                f"{len(report.linked)} koppelingen, {len(report.warnings)} waarschuwingen."
            )

    def show_about(self):
        QMessageBox.about(
            self,
            "Over TruckForge Studio",
            f"{VERSION_INFO.product_name}\nVersie {VERSION_INFO.release_version}\n"
            f"Build {VERSION_INFO.build}\n\nProfessionele ETS2/ATS paintjob-editor.\n\n{ATTRIBUTION}\n"
            "https://github.com/Carsmaniac/paintjob-packer",
        )

    def show_diagnostics(self):
        QMessageBox.information(
            self, "TruckForge Studio Diagnostiek", diagnostic_report(self.context)
        )

    def open_log_directory(self):
        debug = debug_diagnostics()
        if debug is None:
            self.set_status("Debug logging is niet geïnitialiseerd.")
            return
        debug.log_dir.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(debug.log_dir)))
        DeveloperDiagnosticsService.log("SESSION", "Logmap geopend")

    def open_development_directory(self):
        directory = self.context.project_root / "docs" / "development"
        directory.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(directory)))
        DeveloperDiagnosticsService.log("SESSION", "Development folder geopend")

    def open_crash_reports(self):
        self.open_log_directory()

    def open_diagnostics_directory(self):
        debug = debug_diagnostics()
        if debug is None:
            return
        debug.reports_dir.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(debug.reports_dir)))

    def archive_current_session(self):
        self._run_log_operation("archive_current_session", "Huidige sessie gearchiveerd")

    def start_new_test_session(self):
        self._run_log_operation("start_new_test_session", "Nieuwe testsessie gestart")

    def clear_session_logs(self):
        self._run_log_operation("clear_session_logs", "Sessielogs veilig gearchiveerd")

    def clear_crash_logs(self):
        self._run_log_operation("clear_crash_logs", "Crashlogs veilig gearchiveerd")

    def clear_diagnostics(self):
        self._run_log_operation("clear_diagnostics", "Diagnostiek veilig gearchiveerd")

    def clear_all_rc_logs(self):
        self._run_log_operation("clear_all_rc_logs", "Alle RC-logs veilig gearchiveerd")

    def _run_log_operation(self, method_name, completed_message):
        debug = debug_diagnostics()
        if debug is None:
            self.set_status("RC-diagnostiek is niet geïnitialiseerd.")
            return
        destination = getattr(debug, method_name)()
        if destination is None:
            self.set_status("Geen bestanden om te archiveren.")
            return
        self.set_status(f"{completed_message}: {destination}")

    def permanently_delete_archived_logs(self):
        debug = debug_diagnostics()
        if debug is None:
            return
        answer = QMessageBox.question(
            self,
            "Gearchiveerde logs definitief verwijderen",
            "Alle bestanden onder logs/archive worden definitief verwijderd. "
            "Dit kan niet ongedaan worden gemaakt. Doorgaan?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        removed = debug.permanently_delete_archived_logs()
        self.set_status(
            "Gearchiveerde logs definitief verwijderd."
            if removed else "Geen gearchiveerde logs gevonden."
        )

    def show_rc_status(self):
        self._open_development_file("codex_status.md")

    def show_open_bugs(self):
        self._open_development_file("BUGS.md")

    def show_performance(self):
        self._open_development_file("performance.md")

    def show_build_information(self):
        debug = debug_diagnostics()
        if debug is None:
            return
        details = debug.build_information()
        QMessageBox.information(
            self, "Build Information",
            "\n".join(f"{key}: {value}" for key, value in details.items()),
        )

    def show_git_information(self):
        debug = debug_diagnostics()
        if debug is None:
            return
        details = debug.git_information()
        QMessageBox.information(
            self, "Git Information",
            "\n".join(f"{key}: {value}" for key, value in details.items()),
        )

    def _open_development_file(self, filename):
        path = self.context.project_root / "docs" / "development" / filename
        if not path.is_file():
            self.set_status(f"Diagnostisch bestand ontbreekt: {filename}")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def export_diagnostic_report(self):
        debug = debug_diagnostics()
        if debug is None:
            self.set_status("Debug logging is niet geïnitialiseerd.")
            return
        path = debug.export_report()
        self.set_status(f"Diagnostisch rapport opgeslagen: {path}")
        QMessageBox.information(self, "Diagnostisch rapport", f"Rapport opgeslagen:\n{path}")

    def toggle_debug_logging(self, enabled):
        debug = debug_diagnostics()
        if debug is None:
            self.action_debug_logging.setChecked(False)
            self.set_status("Debug logging is niet geïnitialiseerd.")
            return
        debug.set_enabled(enabled)
        self.set_status("Debug logging aan." if enabled else "Debug logging uit.")
    # =====================================================
    # Nieuwe ETS2 Skin
    # =====================================================

    def new_skin(self):

        if not self.active_game:
            self.set_status("Selecteer eerst Euro Truck Simulator 2 of American Truck Simulator.")
            return
        self.asset_browser.set_game(self.active_game)
        self.asset_dock.show()
        self.asset_dock.raise_()
        self.set_status("Kies een truck of trailer; het project start direct.")
        return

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

        DeveloperDiagnosticsService.log(
            "PROJECT", "Nieuw project", truck=truck.name,
            manufacturer=truck.manufacturer,
            canvas=f"{truck.canvas_width}x{truck.canvas_height}",
            template=truck.uv_template,
        )

    # =====================================================
    # Open Afbeelding
    # =====================================================

    def new_layer(self):
        if self.canvas is None:
            return
        project = self.context.project.current or self.context.project.create()
        width, height = project.metadata.get("canvas_size", (1024, 1024))
        number = 1 + sum(
            layer.metadata.get("role") == "paint" for layer in project.layers.all()
        )
        layer = LayerFactory.blank(width, height, f"Laag {number}")
        if self.canvas.project is not project:
            self.canvas.set_project(project)
        project.layers.add_atomic(
            layer, self.context.history, self.context.selection, select=True
        )
        self.context.project.modified()
        self.canvas.refresh()
        self.refresh_ui()
        if hasattr(self, "workspace_stack"):
            self.workspace_stack.setCurrentWidget(self.canvas)
        self.set_status(f"{layer.name} toegevoegd.")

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
            DeveloperDiagnosticsService.log("PROJECT", "Import", type="image", path=filename)
            project, layer = self.context.editor_workflow.import_image(filename)
            self.canvas.set_project(project)
            self.canvas.refresh()
            self.canvas.select_item(layer)
            self.refresh_ui()

            self.set_status(
                "Afbeelding geopend."
            )

        except Exception as e:
            DeveloperDiagnosticsService.log("EXCEPTIONS", "Afbeelding importeren mislukt", error=e)
            self.set_status(
                str(e)
            )

    # =====================================================
    # Opslaan
    # =====================================================

    def save_project(self):
        project = self.context.project.current
        if project is None:
            self.set_status("Selecteer eerst een truck of trailer.")
            return
        try:
            DeveloperDiagnosticsService.log("PROJECT", "Opslaan", project=project.name)
            result = self.context.save_service.save(project)
            message = f"Project en SCS opgeslagen: {result.export.archive}"
            if result.installed_mod:
                message += f" | Auto Export: {result.installed_mod}"
            self.set_status(message)
        except Exception as error:
            DeveloperDiagnosticsService.log("EXCEPTIONS", "Opslaan of exporteren mislukt", error=error)
            self.set_status(f"Opslaan mislukt: {error}")
            UserErrorDialog(
                "Opslaan of exporteren mislukt", error,
                diagnostic_report(self.context),
                self.context.settings.directory,
                self,
            ).exec()
    # =====================================================
    # Layout
    # =====================================================

    def create_layout(self):
        self.toolbar = ToolBar()
        self.toolbar.toolChanged.connect(self.tool_changed)
        self.toolbar.descriptionChanged.connect(
            lambda description: self.set_status(description or "Klaar")
        )
        self.toolbar.gameChanged.connect(self.set_active_game)
        self.canvas = Canvas(self.context)
        self.canvas.layerChanged.connect(lambda layer: self.refresh_layers())

        # Kept as a service-facing compatibility widget during the migration;
        # it is no longer part of the visible startup workflow.
        self.dashboard = Dashboard(self.context)
        self.dashboard.newProjectRequested.connect(self.new_skin)
        self.dashboard.openProjectRequested.connect(self.open_project)
        self.dashboard.scanRequested.connect(self.rescan_assets)
        self.dashboard.gameConnectRequested.connect(self.open_game_connection)
        self.dashboard.templateLibraryRequested.connect(self.add_template_library)
        self.dashboard.assetManagerRequested.connect(self.open_asset_manager)
        self.workspace_stack = QStackedWidget()
        self.workspace_stack.addWidget(self.canvas)
        self.workspace_stack.setCurrentWidget(self.canvas)

        self.color_panel = ColorPanel(
            self.context.primary_color,
            self.context.secondary_color,
            self.context.brush_size,
        )
        self.color_panel.primaryChanged.connect(self.set_primary_color)
        self.color_panel.secondaryChanged.connect(self.set_secondary_color)
        self.color_panel.brushSizeChanged.connect(self.set_brush_size)
        self.context.tools.tools["color_picker"].colorPicked.connect(
            lambda color, secondary: (
                self.color_panel.set_secondary(color)
                if secondary else self.color_panel.set_primary(color)
            )
        )
        self.property_panel = PropertyPanel()
        self.layer_panel = LayerPanel()
        self.layer_panel.descriptionChanged.connect(
            lambda description: self.set_status(description or "Klaar")
        )

        self.studio_shell = StudioShell(
            self.toolbar,
            self.workspace_stack,
            self.property_panel,
            self.layer_panel,
            color_panel=self.color_panel,
        )
        context_bar = self.studio_shell.context_bar
        context_bar.zoomInRequested.connect(self.canvas.zoom_in)
        context_bar.zoomOutRequested.connect(self.canvas.zoom_out)
        context_bar.fitRequested.connect(self.canvas.fit_project)
        context_bar.actualSizeRequested.connect(self.canvas.reset_zoom)
        self.toolbar.toolChanged.connect(context_bar.set_tool)
        self.canvas.viewport.zoomChanged.connect(self.status.set_zoom)
        self.canvas.viewport.cursorPositionChanged.connect(self.status.set_coordinates)
        self.setCentralWidget(self.studio_shell)

        self.canvas.selection_manager.selectionChanged.connect(self.update_property_panel)
        self.canvas.selection_manager.selectionChanged.connect(self.refresh_layers)
        self.canvas.selection_manager.selectionChanged.connect(
            lambda: self.status.set_selection_count(self.context.selection.count)
        )

        self.layer_panel.layersSelected.connect(self.select_layers_from_panel)

        self.layer_panel.visibilityChanged.connect(self.set_layer_visibility)
        self.layer_panel.lockChanged.connect(self.set_layer_lock)
        self.layer_panel.addRequested.connect(self.new_layer)
        self.layer_panel.deleteRequested.connect(self.delete_layer)
        self.layer_panel.duplicateRequested.connect(self.duplicate_layer)
        self.layer_panel.moveUpRequested.connect(self.move_layer_up)
        self.layer_panel.moveDownRequested.connect(self.move_layer_down)
        self.layer_panel.renameRequested.connect(self.rename_layer)
        self.layer_panel.orderRequested.connect(self.reorder_layers)
        self.property_panel.opacityChanged.connect(self.set_layer_opacity)
        self.property_panel.blendModeChanged.connect(self.set_layer_blend_mode)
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
            self.ai_panel.focus_prompt()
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
        labels = {
            "move": "Verplaatsen", "selection": "Selecteren", "paint": "Penseel",
            "eraser": "Gum", "fill": "Vullen",
        }
        self.status.set_tool(labels.get(tool, tool.title()))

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

        item = self.canvas.active_layer()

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

    def select_layers_from_panel(self, layers):
        if self.canvas is None:
            return
        self.canvas.select_layers(layers, self.layer_panel.current_layer())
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
            self.canvas.selected_layers(),
        )

    def set_layer_visibility(self, layer, visible):
        if self.canvas.project.layers.set_visibility_atomic(
            self._object_layers(layer), visible,
            self.context.history, self.context.selection,
        ):
            self._finish_layer_edit("Zichtbaarheid gewijzigd")

    def set_layer_lock(self, layer, locked):
        if self.canvas.project.layers.set_locked_atomic(
            self._object_layers(layer), locked,
            self.context.history, self.context.selection,
        ):
            self._finish_layer_edit("Vergrendeling gewijzigd")

    def rename_layer(self, layer, name):
        if self.canvas.project.layers.rename_atomic(
            layer, name, self.context.history, self.context.selection
        ):
            self._finish_layer_edit("Laag hernoemd")

    def reorder_layers(self, ordered_layers):
        if self.canvas.project.layers.reorder_atomic(
            ordered_layers, self.context.history, self.context.selection
        ):
            self._finish_layer_edit("Lagen herschikt")

    def set_layer_opacity(self, value):
        if self.canvas.project.layers.set_opacity_atomic(
            self.canvas.selected_layers(), value,
            self.context.history, self.context.selection,
        ):
            self._finish_layer_edit("Dekking gewijzigd")

    def set_layer_blend_mode(self, mode):
        if self.canvas.project.layers.set_blend_mode_atomic(
            self.canvas.selected_layers(), mode,
            self.context.history, self.context.selection,
        ):
            self._finish_layer_edit("Overvloeimodus gewijzigd")

    def _finish_layer_edit(self, status):
        self.canvas.project.modified = True
        self.canvas.refresh()
        self.refresh_ui()
        self.set_status(status)

    def delete_layer(self, layer):
        layers = self._object_layers(layer)
        if self.context.clipboard.delete(self.canvas.project.layers, layers):
            self._finish_object_operation("Lagen verwijderd")

    def duplicate_layer(self, layer):
        layers = self._object_layers(layer)
        if self.context.clipboard.duplicate(self.canvas.project.layers, layers):
            self._finish_object_operation("Lagen gedupliceerd")

    def copy_layers(self):
        count = self.context.clipboard.copy(self.canvas.selected_layers())
        if count:
            self.set_status(f"{count} {'laag' if count == 1 else 'lagen'} gekopieerd")

    def cut_layers(self):
        layers = self.canvas.selected_layers()
        if self.context.clipboard.cut(self.canvas.project.layers, layers):
            self._finish_object_operation("Lagen geknipt")

    def paste_layers(self):
        if self.context.clipboard.paste(self.canvas.project.layers):
            self._finish_object_operation("Lagen geplakt")

    def paste_layers_in_place(self):
        if self.context.clipboard.paste(self.canvas.project.layers, in_place=True):
            self._finish_object_operation("Lagen op oorspronkelijke positie geplakt")

    def duplicate_selected_layers(self):
        layers = self.canvas.selected_layers()
        if self.context.clipboard.duplicate(self.canvas.project.layers, layers):
            self._finish_object_operation("Lagen gedupliceerd")

    def delete_selected_layers(self):
        layers = self.canvas.selected_layers()
        if self.context.clipboard.delete(self.canvas.project.layers, layers):
            self._finish_object_operation("Lagen verwijderd")

    def _object_layers(self, requested=None):
        selected = self.canvas.selected_layers()
        if requested is not None and any(layer is requested for layer in selected):
            return selected
        return (requested,) if requested is not None else selected

    def _finish_object_operation(self, status):
        self.canvas.project.modified = True
        self.canvas.refresh()
        self.refresh_ui()
        self.set_status(status)

    def move_layer_up(self, layer):
        if self.canvas.project.layers.move_atomic(
            self._object_layers(layer), 1,
            self.context.history, self.context.selection,
        ):
            self._finish_layer_edit("Lagen omhoog verplaatst")

    def move_layer_down(self, layer):
        if self.canvas.project.layers.move_atomic(
            self._object_layers(layer), -1,
            self.context.history, self.context.selection,
        ):
            self._finish_layer_edit("Lagen omlaag verplaatst")

    # =====================================================
    # Canvas Helpers
    # =====================================================

    def selected_item(self):

        if self.canvas is None:
            return None

        return self.canvas.selected_item()

    # -----------------------------------------------------

    def has_selection(self):
        return bool(self.canvas and self.canvas.selected_layers())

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

        title = f"{self.brand.app_name} {self.brand.release_version} — Build {self.brand.build}"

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
        self.setStyleSheet(studio_stylesheet())
    def undo(self):
        command = self.context.history.undo()
        if command:
            if getattr(command, "requires_render", False):
                self.canvas.refresh(); self.refresh_ui()
            else:
                self.canvas.update_handles(); self.update_property_panel(); self.refresh_layers()
            self.set_status(f"Ongedaan gemaakt: {command.description}")

    def redo(self):
        command = self.context.history.redo()
        if command:
            if getattr(command, "requires_render", False):
                self.canvas.refresh(); self.refresh_ui()
            else:
                self.canvas.update_handles(); self.update_property_panel(); self.refresh_layers()
            self.set_status(f"Opnieuw uitgevoerd: {command.description}")
