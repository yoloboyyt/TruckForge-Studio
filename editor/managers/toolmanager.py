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


class ToolManager:

    def __init__(self, context):

        self.context = context

        self.tools = {}

        self.current = None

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
        }
        self.current = self.tools["selection"]

    # =====================================================
    # Public
    # =====================================================

    def set(self, name):

        if name not in self.tools:
            return

        if self.current:

            self.current.deactivate()

        self.current = self.tools[name]

        self.current.activate()

    def set_tool(self, name):
        self.set(name)
