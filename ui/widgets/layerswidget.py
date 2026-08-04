from PySide6.QtWidgets import QListWidget


class LayersWidget(QListWidget):

    def __init__(self):

        super().__init__()

    def refresh(self, layer_manager):

        self.clear()

        for layer in reversed(layer_manager.layers):

            self.addItem(layer.name)
