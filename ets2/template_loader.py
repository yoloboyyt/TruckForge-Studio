from pathlib import Path

from PySide6.QtGui import QPixmap


class TemplateLoader:

    def __init__(self):

        self.current_template = None

    # -------------------------------------------------
    # Load
    # -------------------------------------------------

    def load(self, truck):

        if truck is None:
            return None

        path = Path(
            truck.uv_template
        )

        if not path.exists():
            return None

        self.current_template = path

        return QPixmap(
            str(path)
        )

    # -------------------------------------------------
    # Path
    # -------------------------------------------------

    def path(self):

        return self.current_template

    # -------------------------------------------------
    # Exists
    # -------------------------------------------------

    def exists(self):

        return self.current_template is not None
