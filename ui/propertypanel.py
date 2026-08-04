from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QFormLayout,
    QLabel,
    QDoubleSpinBox,
    QVBoxLayout,
    QGroupBox
)


class PropertyPanel(QWidget):

    def __init__(self):

        super().__init__()

        self.setMinimumWidth(260)

        self.build_ui()

    # ----------------------------------------------------
    # UI
    # ----------------------------------------------------

    def build_ui(self):

        layout = QVBoxLayout(self)

        # ----------------------------------------
        # Transform
        # ----------------------------------------

        transform = QGroupBox("Transform")

        form = QFormLayout()

        self.pos_x = QDoubleSpinBox()
        self.pos_y = QDoubleSpinBox()

        self.width = QDoubleSpinBox()
        self.height = QDoubleSpinBox()

        self.rotation = QDoubleSpinBox()

        self.opacity = QDoubleSpinBox()

        for box in (

            self.pos_x,
            self.pos_y,
            self.width,
            self.height,
            self.rotation,
            self.opacity

        ):

            box.setRange(-100000, 100000)

        self.opacity.setRange(0, 1)
        self.opacity.setSingleStep(0.05)

        form.addRow("X", self.pos_x)
        form.addRow("Y", self.pos_y)

        form.addRow("Width", self.width)
        form.addRow("Height", self.height)

        form.addRow("Rotation", self.rotation)

        form.addRow("Opacity", self.opacity)

        transform.setLayout(form)

        layout.addWidget(transform)

        layout.addStretch()

    # ----------------------------------------------------
    # Update
    # ----------------------------------------------------

    def set_item(self, item):

        if item is None:
            return

        if not hasattr(item, "position"):
            return

        self.pos_x.setValue(item.position.x())

        self.pos_y.setValue(item.position.y())

        self.width.setValue(
            float(getattr(item, "width", 0)) * float(getattr(item, "scale_x", 1.0))
        )

        self.height.setValue(
            float(getattr(item, "height", 0)) * float(getattr(item, "scale_y", 1.0))
        )

        self.rotation.setValue(float(item.rotation))

        self.opacity.setValue(float(item.opacity))
