from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QPushButton, QWidget


class ToolBar(QWidget):
    toolChanged = Signal(str)

    def __init__(self):
        super().__init__()
        self.setObjectName("TopToolBar")
        self.buttons = {}
        self._build()
        self.highlight("selection")

    def _build(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(6)
        self.add_button(layout, "📁  Asset Browser", "asset_browser", width=166)
        self._separator(layout)
        for icon, name, tip in (
            ("🖱", "selection", "Selecteren"), ("✋", "move", "Verplaatsen"),
            ("◩", "scale", "Schalen"), ("↻", "rotate", "Draaien"),
            ("🖌", "paint", "Penseel"), ("▧", "fill", "Vullen"), ("⌫", "eraser", "Gum"),
        ):
            self.add_button(layout, icon, name, tooltip=tip)
        self._separator(layout)
        self.add_button(layout, "📂", "open", tooltip="Afbeelding openen")
        self.add_button(layout, "💾", "save", tooltip="Opslaan")
        self._separator(layout)
        self.add_button(layout, "🤖", "ai", tooltip="AI Builder")
        layout.addStretch()

    @staticmethod
    def _separator(layout):
        separator = QFrame(); separator.setFrameShape(QFrame.Shape.VLine); layout.addWidget(separator)

    def add_button(self, layout, text, name, width=38, tooltip=""):
        button = QPushButton(text)
        button.setFixedSize(width, 38)
        button.setToolTip(tooltip or text)
        button.clicked.connect(lambda checked=False, tool=name: self.button_clicked(tool))
        layout.addWidget(button)
        self.buttons[name] = button

    def button_clicked(self, tool_name):
        if tool_name not in ("asset_browser", "ai", "open", "save"):
            self.highlight(tool_name)
        self.toolChanged.emit(tool_name)

    def set_panel_active(self, name, active):
        button = self.buttons.get(name)
        if button:
            button.setStyleSheet(
                "QPushButton{background:#3b3218;color:#D4AF37;border:1px solid #D4AF37;border-radius:5px;font-size:14px;font-weight:bold;}"
                if active else
                "QPushButton{background:#2A2A2A;color:white;border:1px solid #3b3b3b;border-radius:5px;font-size:14px;} QPushButton:hover{border-color:#D4AF37;}"
            )

    def highlight(self, active_tool):
        normal = "QPushButton{background:#2A2A2A;color:white;border:1px solid #3b3b3b;border-radius:5px;font-size:15px;} QPushButton:hover{border-color:#D4AF37;}"
        selected = "QPushButton{background:#3b3218;color:#D4AF37;border:1px solid #D4AF37;border-radius:5px;font-size:15px;font-weight:bold;}"
        for name, button in self.buttons.items():
            if name not in ("asset_browser", "ai", "open", "save"):
                button.setStyleSheet(selected if name == active_tool else normal)
