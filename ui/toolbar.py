from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
)


class ToolBar(QWidget):

    toolChanged = Signal(str)

    def __init__(self):
        super().__init__()

        self.setObjectName("TopToolBar")

        self.buttons = {}

        self.build_ui()

        self.highlight("selection")

    # -------------------------------------------------
    # UI
    # -------------------------------------------------

    def build_ui(self):

        layout = QHBoxLayout(self)

        layout.setContentsMargins(8, 6, 8, 6)

        layout.setSpacing(6)

        title = QLabel("TOOLS")

        title.setObjectName("ToolbarTitle")

        layout.addWidget(title)

        layout.addSpacing(15)

        self.add_button(layout, "🖱", "selection")
        self.add_button(layout, "✋", "move")
        self.add_button(layout, "📏", "scale")
        self.add_button(layout, "🔄", "rotate")
        self.add_button(layout, "🖌", "paint")
        self.add_button(layout, "▧", "fill")
        self.add_button(layout, "⌫", "eraser")

        separator = QFrame()
        separator.setFrameShape(QFrame.VLine)

        layout.addWidget(separator)

        self.add_button(layout, "📂", "open")
        self.add_button(layout, "💾", "save")

        separator2 = QFrame()
        separator2.setFrameShape(QFrame.VLine)

        layout.addWidget(separator2)

        self.add_button(layout, "🤖", "ai")
    # -------------------------------------------------
    # Buttons
    # -------------------------------------------------

    def add_button(self, layout, icon, tool_name):

        button = QPushButton(icon)

        button.setFixedSize(38, 38)

        button.clicked.connect(
            lambda _, name=tool_name: self.button_clicked(name)
        )

        layout.addWidget(button)

        self.buttons[tool_name] = button

    def button_clicked(self, tool_name):

        self.highlight(tool_name)

        self.toolChanged.emit(tool_name)        

    # -------------------------------------------------
    # Highlight
    # -------------------------------------------------

    def highlight(self, active_tool):

        normal = """
            QPushButton{
                background:#2A2A2A;
                color:white;
                border:none;
                border-radius:6px;
                font-size:18px;
            }

            QPushButton:hover{
                background:#404040;
            }
        """

        selected = """
            QPushButton{
                background:#10A37F;
                color:white;
                border:none;
                border-radius:6px;
                font-size:18px;
                font-weight:bold;
            }
        """

        for name, button in self.buttons.items():

            if name == active_tool:
                button.setStyleSheet(selected)
            else:
                button.setStyleSheet(normal)
