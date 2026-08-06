"""
========================================================
ETS2 AI Skin Studio V3

Base Tool

Version : 3.0.0
========================================================
"""

from PySide6.QtCore import QObject, Qt


class Tool(QObject):

    cursor = Qt.CursorShape.ArrowCursor

    def __init__(self, context):

        super().__init__()

        self.context = context
        self.active = False

    # =====================================================
    # Mouse
    # =====================================================

    def mouse_press(self, event, canvas):

        pass

    def mouse_move(self, event, canvas):

        pass

    def mouse_release(self, event, canvas):

        pass

    def hover_move(self, event, canvas):

        pass

    def hover_leave(self, canvas):

        pass

    # =====================================================
    # Keyboard
    # =====================================================

    def key_press(self, event, canvas):

        pass

    def key_release(self, event, canvas):

        pass

    # =====================================================
    # Lifecycle
    # =====================================================

    def activate(self):
        self.active = True

    def deactivate(self):
        self.active = False
