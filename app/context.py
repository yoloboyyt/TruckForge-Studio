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
from PySide6.QtGui import QColor


class AppContext:

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self):

        # Project

        self.project = ProjectManager()

        # Managers

        self.layers = LayerManager()

        self.selection = SelectionManager()

        self.history = HistoryManager()

        self.tools = ToolManager(self)

        # Future

        self.ai = None

        self.export = None

        self.render = None

        self.settings = None

        self.branding = None

        self.primary_color = QColor("#000000")
        self.secondary_color = QColor("#ffffff")
        self.brush_size = 12
