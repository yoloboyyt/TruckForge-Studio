from dataclasses import dataclass
from pathlib import Path


@dataclass
class Truck:

    # ----------------------------------------
    # Algemene informatie
    # ----------------------------------------

    id: str

    name: str

    manufacturer: str

    game: str = "ETS2"

    # ----------------------------------------
    # Template
    # ----------------------------------------

    uv_template: str = ""

    preview_image: str = ""

    icon: str = ""

    # ----------------------------------------
    # Canvas
    # ----------------------------------------

    canvas_width: int = 4096

    canvas_height: int = 4096

    # ----------------------------------------
    # Export
    # ----------------------------------------

    paintjob_folder: str = ""

    material_name: str = ""

    supports_metallic: bool = True

    supports_window_skin: bool = False

    # ----------------------------------------
    # Helpers
    # ----------------------------------------

    @property
    def template_path(self):

        return Path(
            self.uv_template
        )

    @property
    def preview_path(self):

        return Path(
            self.preview_image
        )

    @property
    def icon_path(self):

        return Path(
            self.icon
        )
