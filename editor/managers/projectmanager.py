class ProjectManager:

    def __init__(self):

        self.project_name = "Nieuw Project"

        self.modified = False

    def set_modified(self):

        self.modified = True

    def clear_modified(self):

        self.modified = False
