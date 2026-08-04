from PySide6.QtCore import QObject, Signal


class SelectionManager(QObject):
    """
    Beheert de selectie van objecten op het canvas.
    """

    selectionChanged = Signal()

    def __init__(self):
        super().__init__()

        self._items = []

    @property
    def items(self):
        return self._items

    def clear(self):
        """Verwijder de huidige selectie."""
        for item in self._items:
            item.setSelected(False)

        self._items.clear()
        self.selectionChanged.emit()

    def select(self, item, append=False):
        """
        Selecteer een object.

        append=True -> Ctrl-selectie
        """

        if item is None:
            if not append:
                self.clear()
            return

        if not append:
            self.clear()

        if item not in self._items:
            self._items.append(item)
            item.setSelected(True)

        self.selectionChanged.emit()

    def deselect(self, item):
        if item in self._items:
            item.setSelected(False)
            self._items.remove(item)
            self.selectionChanged.emit()

    def is_selected(self, item):
        return item in self._items

    def first(self):
        if self._items:
            return self._items[0]
        return None

    def count(self):
        return len(self._items)
