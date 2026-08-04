"""
========================================================
ETS2 AI Skin Studio V3

Project Manager

Version : 3.0.0
========================================================
"""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal

from editor.project.project import Project


class ProjectManager(QObject):

    # =====================================================
    # Signals
    # =====================================================

    projectCreated = Signal(Project)
    projectOpened = Signal(Project)
    projectClosed = Signal()
    projectModified = Signal(Project)
    projectSaved = Signal(Project)

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self):

        super().__init__()

        self.current: Project | None = None

    # =====================================================
    # Create
    # =====================================================

    def create(self):

        self.current = Project()

        self.projectCreated.emit(self.current)

        return self.current

    # =====================================================
    # Close
    # =====================================================

    def close(self):

        self.current = None

        self.projectClosed.emit()

    # =====================================================
    # Helpers
    # =====================================================

    @property
    def has_project(self):

        return self.current is not None

    def modified(self):

        if self.current:

            self.current.modified = True

            self.projectModified.emit(self.current)

    def saved(self):

        if self.current:

            self.current.modified = False

            self.projectSaved.emit(self.current)
