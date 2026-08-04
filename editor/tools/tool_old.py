from abc import ABC


class Tool(ABC):
    """
    Basisklasse voor alle editor tools.
    """

    name = "Tool"

    def activate(self, canvas):
        pass

    def deactivate(self, canvas):
        pass

    def mouse_press(self, canvas, event):
        pass

    def mouse_move(self, canvas, event):
        pass

    def mouse_release(self, canvas, event):
        pass

    def wheel(self, canvas, event):
        pass
