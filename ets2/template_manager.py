from pathlib import Path

from PySide6.QtGui import QPixmap


class TemplateManager:

    def __init__(self):

        self.current_truck = None

    # -------------------------------------------------
    # Load Truck
    # -------------------------------------------------

    def load(self, truck):

        self.current_truck = truck

    # -------------------------------------------------
    # Current Truck
    # -------------------------------------------------

    def truck(self):

        return self.current_truck

    # -------------------------------------------------
    # Template Path
    # -------------------------------------------------

    def template_path(self):

        if self.current_truck is None:
            return None

        return Path(
            self.current_truck.uv_template
        )

    # -------------------------------------------------
    # Pixmap
    # -------------------------------------------------

    def pixmap(self):

        path = self.template_path()

        if path is None:
            return None

        if not path.exists():
            return None

        return QPixmap(str(path))
