from uuid import uuid4


class Layer:

    def __init__(self, item, name="Layer"):

        self.id = str(uuid4())

        self.name = name

        self.item = item

        self.visible = True

        self.locked = False

    def show(self):

        self.visible = True

        self.item.setVisible(True)

    def hide(self):

        self.visible = False

        self.item.setVisible(False)

    def lock(self):

        self.locked = True

    def unlock(self):

        self.locked = False
