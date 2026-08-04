from pathlib import Path


class Project:

    def __init__(self):

        self.clear()

    # -------------------------------------------------
    # Clear
    # -------------------------------------------------

    def clear(self):

        self.truck = None

        self.name = "Nieuw Project"

        self.author = ""

        self.company = ""

        self.canvas_width = 4096

        self.canvas_height = 4096

        self.file_path = None

        self.modified = False

    # -------------------------------------------------
    # Truck
    # -------------------------------------------------

    def set_truck(self, truck):

        self.truck = truck

        self.canvas_width = truck.canvas_width

        self.canvas_height = truck.canvas_height

        self.modified = True

    # -------------------------------------------------
    # Save Path
    # -------------------------------------------------

    def set_path(self, path):

        self.file_path = Path(path)

    # -------------------------------------------------
    # Modified
    # -------------------------------------------------

    def mark_modified(self):

        self.modified = True

    def mark_saved(self):

        self.modified = False
