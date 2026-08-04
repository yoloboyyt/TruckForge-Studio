from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
)
from app.version import VERSION_INFO


class Sidebar(QWidget):

    itemActivated = Signal(str)

    def __init__(self):
        super().__init__()

        self.setObjectName("Sidebar")

        self.build_ui()

    # -------------------------------------------------
    # UI
    # -------------------------------------------------

    def build_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(10, 10, 10, 10)

        layout.setSpacing(8)

        # -----------------------------------------
        # Logo
        # -----------------------------------------

        title = QLabel(VERSION_INFO.product_name)

        title.setObjectName("SidebarTitle")

        layout.addWidget(title)

        version = QLabel(f"Versie {VERSION_INFO.release_version}\nBuild {VERSION_INFO.build}")

        version.setObjectName("SidebarVersion")

        layout.addWidget(version)

        # -----------------------------------------
        # Search
        # -----------------------------------------

        self.search = QLineEdit()

        self.search.setPlaceholderText(
            "🔍 Search..."
        )

        self.search.textChanged.connect(
            self.filter_items
        )

        layout.addWidget(self.search)

        # -----------------------------------------
        # Browser
        # -----------------------------------------

        self.list = QListWidget()

        self.populate()

        self.list.itemDoubleClicked.connect(
            self.item_double_clicked
        )

        layout.addWidget(self.list, 1)

    # -------------------------------------------------
    # Populate
    # -------------------------------------------------

    def populate(self):

        self.list.clear()

        items = [

            "📁 New Project",
            "📂 Open Project",

            "",

            "⭐ Favorites",

            "",

            "🚛 Trucks",

            "DAF",
            "MAN",
            "Mercedes",
            "Renault",
            "Scania",
            "Volvo",

            "",

            "🚚 Trailers",

            "Krone",
            "Schmitz",
            "Schwarzmüller",

            "",

            "🤖 AI Studio",

            "",

            "⚙ Settings"

        ]

        for text in items:

            self.list.addItem(
                QListWidgetItem(text)
            )

    # -------------------------------------------------
    # Search
    # -------------------------------------------------

    def filter_items(self, text):

        text = text.lower()

        for i in range(self.list.count()):

            item = self.list.item(i)

            visible = text in item.text().lower()

            item.setHidden(not visible)

    # -------------------------------------------------
    # Events
    # -------------------------------------------------

    def item_double_clicked(self, item):

        self.itemActivated.emit(
            item.text()
        )
