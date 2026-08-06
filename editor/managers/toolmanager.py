"""
========================================================
ETS2 AI Skin Studio V3

Tool Manager

Version : 3.0.0
========================================================
"""

from editor.tools.movetool import MoveTool
from editor.tools.rotatetool import RotateTool
from editor.tools.scaletool import ScaleTool
from editor.tools.selectiontool import SelectionTool
from editor.tools.painttool import PaintTool
from editor.tools.erasertool import EraserTool
from editor.tools.filltool import FillTool
from editor.tools.colorpickertool import ColorPickerTool
from app.developer_diagnostics import DeveloperDiagnosticsService
from PySide6.QtCore import QObject, Signal


class ToolManager(QObject):

    toolChanged = Signal(str, object)

    def __init__(self, context):
        super().__init__()
        self.context = context

        self.tools = {}

        self.current = None
        self.current_name = None

        self.register()

    # =====================================================
    # Register
    # =====================================================

    def register(self):

        self.tools = {
            "selection": SelectionTool(self.context),
            "move": MoveTool(self.context),
            "scale": ScaleTool(self.context),
            "rotate": RotateTool(self.context),
            "paint": PaintTool(self.context),
            "eraser": EraserTool(self.context),
            "fill": FillTool(self.context),
            "color_picker": ColorPickerTool(self.context),
        }
        self.current = self.tools["selection"]
        self.current_name = "selection"
        self.current.activate()

    # =====================================================
    # Public
    # =====================================================

    def set(self, name):

        if name not in self.tools:
            DeveloperDiagnosticsService.log("WARNINGS", "Onbekend gereedschap", tool=name)
            return

        if self.current_name == name:
            return

        if self.current:
            self.current.deactivate()
        self.context.transform.cancel()

        self.current = self.tools[name]
        self.current_name = name

        self.current.activate()
        DeveloperDiagnosticsService.log("EDITOR", f"{type(self.current).__name__}", tool=name)
        self.toolChanged.emit(name, self.current)

    def set_tool(self, name):
        self.set(name)
