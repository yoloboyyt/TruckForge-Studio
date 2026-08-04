from PySide6.QtWidgets import QWidget,QHBoxLayout,QLineEdit,QPushButton


class TopBar(QWidget):

    def __init__(self):

        super().__init__()

        layout=QHBoxLayout(self)

        self.search=QLineEdit()
        self.search.setPlaceholderText("🔍 Zoek alles...")

        self.ai=QPushButton("🤖 AI")

        self.export=QPushButton("📦 Export")

        layout.addWidget(self.search)

        layout.addWidget(self.ai)

        layout.addWidget(self.export)
