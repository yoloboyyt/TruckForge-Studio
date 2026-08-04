from editor.tools.selectiontool import SelectionTool
from editor.tools.movetool import MoveTool
from editor.tools.scaletool import ScaleTool
from editor.tools.rotatetool import RotateTool


class ToolManager:

    def __init__(self):

        self.tools = {}

        self.active_tool = None

        self.register_tool("selection", SelectionTool())
        self.register_tool("move", MoveTool())
        self.register_tool("scale", ScaleTool())
        self.register_tool("rotate", RotateTool())

        self.set_tool("selection")

    # ----------------------------------------
    # Register
    # ----------------------------------------

    def register_tool(self, name, tool):

        self.tools[name] = tool

    # ----------------------------------------
    # Active Tool
    # ----------------------------------------

    def set_tool(self, name):

        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")

        self.active_tool = self.tools[name]

    def current_tool(self):

        return self.active_tool

    # ----------------------------------------
    # Helpers
    # ----------------------------------------

    def tool(self, name):

        return self.tools.get(name)

    def tool_names(self):

        return list(self.tools.keys())

    def has_tool(self, name):

        return name in self.tools

    def remove_tool(self, name):

        if name in self.tools:
            del self.tools[name]

    def reset(self):

        self.set_tool("selection")
