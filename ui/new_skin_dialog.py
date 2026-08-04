from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QVBoxLayout,
)

from ets2.truck_manager import TruckManager


class NewSkinDialog(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.manager = TruckManager()

        self.setWindowTitle(
            "Nieuwe ETS2 Skin"
        )

        self.setMinimumWidth(400)

        self.build_ui()

    # -------------------------------------------------
    # UI
    # -------------------------------------------------

    def build_ui(self):

        layout = QVBoxLayout(self)

        form = QFormLayout()

        self.truck_box = QComboBox()

        for truck in self.manager.all():

            self.truck_box.addItem(
                truck.name,
                truck.id,
            )

        form.addRow(
            "Truck",
            self.truck_box,
        )

        self.size_label = QLabel()

        form.addRow(
            "Canvas",
            self.size_label,
        )

        self.game_label = QLabel("ETS2")

        form.addRow(
            "Game",
            self.game_label,
        )

        layout.addLayout(form)

        buttons = QDialogButtonBox(

            QDialogButtonBox.StandardButton.Ok
            |
            QDialogButtonBox.StandardButton.Cancel

        )

        buttons.accepted.connect(
            self.accept
        )

        buttons.rejected.connect(
            self.reject
        )

        layout.addWidget(buttons)

        self.truck_box.currentIndexChanged.connect(
            self.update_info
        )

        self.update_info()

    # -------------------------------------------------
    # Update
    # -------------------------------------------------

    def update_info(self):

        truck = self.selected_truck()

        if truck is None:
            return

        self.size_label.setText(

            f"{truck.canvas_width} × {truck.canvas_height}"

        )

    # -------------------------------------------------
    # Selected Truck
    # -------------------------------------------------

    def selected_truck(self):

        truck_id = self.truck_box.currentData()

        return self.manager.get(
            truck_id
        )
