class HistoryManager:
    """
    Houdt wijzigingen bij zodat Undo/Redo mogelijk wordt.
    """

    def __init__(self):
        self.undo_stack = []
        self.redo_stack = []

    def push(self, action):
        """Voeg een nieuwe actie toe."""
        self.undo_stack.append(action)
        self.redo_stack.clear()

    def undo(self):
        """Voer een undo uit."""
        if not self.undo_stack:
            return None

        action = self.undo_stack.pop()
        self.redo_stack.append(action)
        return action

    def redo(self):
        """Voer een redo uit."""
        if not self.redo_stack:
            return None

        action = self.redo_stack.pop()
        self.undo_stack.append(action)
        return action

    def clear(self):
        """Wis de geschiedenis."""
        self.undo_stack.clear()
        self.redo_stack.clear()

    def can_undo(self):
        return len(self.undo_stack) > 0

    def can_redo(self):
        return len(self.redo_stack) > 0
