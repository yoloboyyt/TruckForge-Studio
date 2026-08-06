from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QStatusBar, QWidget, QHBoxLayout

from ui.components import TFLabel, TFStatusChip


class StudioStatusBar(QStatusBar):
    """Presentation-only dashboard fed by coordinator-owned data."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("StudioStatusBar")
        self.setSizeGripEnabled(False)

        self.activity = TFLabel("Klaar", muted=True)
        self.activity.setObjectName("StatusActivity")
        self.addWidget(self.activity, 1)

        host = QWidget(self)
        host.setObjectName("StatusMetrics")
        layout = QHBoxLayout(host)
        layout.setContentsMargins(5, 0, 5, 0)
        layout.setSpacing(13)
        self.tool = TFStatusChip("Selecteren")
        self.document = TFLabel("Document  1024 × 1024 px", muted=True)
        self.zoom = TFLabel("Zoom  100%", muted=True)
        self.dpi = TFLabel("96 DPI", muted=True)
        self.coordinates = TFLabel("Cursor  X 0  Y 0", muted=True)
        self.selection = TFLabel("Selectie  1 laag", muted=True)
        self.task = TFStatusChip("")
        self.memory = TFLabel("", muted=True)
        self.task.hide()
        self.memory.hide()
        for widget in (
            self.tool, self.document, self.zoom, self.dpi,
            self.coordinates, self.selection, self.task, self.memory,
        ):
            layout.addWidget(widget)
        self.addPermanentWidget(host)

    def showMessage(self, message, timeout=0):
        self.activity.setText(message)
        if timeout:
            QTimer.singleShot(timeout, lambda: self.activity.setText("Klaar"))

    def clearMessage(self):
        self.activity.setText("Klaar")

    def set_tool(self, name):
        self.tool.setText(name)

    def set_document_size(self, width, height):
        self.document.setText(f"Document  {int(width)} × {int(height)} px")

    def set_zoom(self, factor):
        self.zoom.setText(f"Zoom  {round(float(factor) * 100)}%")

    def set_dpi(self, dpi):
        self.dpi.setText(f"{round(float(dpi))} DPI")

    def set_coordinates(self, point):
        self.coordinates.setText(f"Cursor  X {round(point.x())}  Y {round(point.y())}")

    def set_selection_count(self, count):
        self.selection.setText(
            f"Selectie  {count} {'laag' if count == 1 else 'lagen'}"
        )

    def set_task(self, text=""):
        self.task.setText(text)
        self.task.setVisible(bool(text))

    def set_memory(self, megabytes=None):
        self.memory.setText(f"Geheugen  {round(megabytes)} MB" if megabytes is not None else "")
        self.memory.setVisible(megabytes is not None)
