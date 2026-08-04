import json
from app.version import VERSION_INFO

from pathlib import Path

from PySide6.QtGui import (
    QPixmap,
    QIcon,
)


class BrandManager:

    def __init__(self):

        self.folder = Path(__file__).resolve().parent

        self.data = {}

        self.reload()

    # -------------------------------------------------
    # Reload
    # -------------------------------------------------

    def reload(self):

        file = self.folder / "branding.json"

        if file.exists():

            with open(
                file,
                "r",
                encoding="utf8",
            ) as f:

                self.data = json.load(f)

        else:

            self.data = {}

    # -------------------------------------------------
    # Get
    # -------------------------------------------------

    def get(
        self,
        key,
        default="",
    ):

        return self.data.get(
            key,
            default,
        )

    def nested(self, section, key, default=""):
        return self.data.get(section, {}).get(key, default)

    # -------------------------------------------------
    # Properties
    # -------------------------------------------------

    @property
    def app_name(self):

        return VERSION_INFO.product_name

    @property
    def version(self):

        return VERSION_INFO.version

    @property
    def build(self):
        return VERSION_INFO.build

    @property
    def release_version(self):
        return VERSION_INFO.release_version

    @property
    def company(self):

        return self.nested("app", "company", self.get("company", ""))

    @property
    def author(self):

        return self.nested("app", "author", self.get("author", ""))

    @property
    def primary_color(self):
        return self.nested("branding", "primaryColor", "#D4AF37")

    def stylesheet(self):
        file = self.folder / "theme.qss"
        return file.read_text(encoding="utf-8") if file.exists() else ""

    # -------------------------------------------------
    # Logo
    # -------------------------------------------------

    def logo(self):

        file = self.folder / "logo.png"

        if file.exists():

            return QPixmap(
                str(file)
            )

        return QPixmap()

    # -------------------------------------------------
    # Icon
    # -------------------------------------------------

    def icon(self):

        file = self.folder / "icon.ico"

        if file.exists():

            return QIcon(
                str(file)
            )

        return QIcon()

    # -------------------------------------------------
    # Splash
    # -------------------------------------------------

    def splash(self):

        file = self.folder / "splash.png"

        if file.exists():

            return QPixmap(
                str(file)
            )

        return QPixmap()
