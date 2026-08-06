from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
)
from ui.components import TFCard, TFDropdown, TFLabel, TFNumberBox, TFPanel, TFStatusChip, TFTitle


class PropertyPanel(TFPanel):

    opacityChanged = Signal(float)
    blendModeChanged = Signal(str)

    def __init__(self):

        super().__init__()

        self._updating = False

        self.setMinimumWidth(260)

        self.build_ui()

    # ----------------------------------------------------
    # UI
    # ----------------------------------------------------

    def build_ui(self):

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 14)
        layout.setSpacing(10)
        layout.addWidget(TFTitle("Eigenschappen"))

        # ----------------------------------------
        # Transform
        # ----------------------------------------

        self.empty_label = TFLabel("Selecteer een laag om eigenschappen te bekijken.", muted=True)
        self.empty_label.setWordWrap(True)
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setObjectName("PropertyEmptyState")
        self.empty_label.setStyleSheet("color: #929aa4; padding: 24px 12px;")
        layout.addWidget(self.empty_label)

        self.transform_group = TFPanel()
        transform_layout = QVBoxLayout(self.transform_group)
        transform_layout.setContentsMargins(0, 0, 0, 0)
        transform_layout.setSpacing(8)

        self.pos_x = TFNumberBox(suffix=" px")
        self.pos_y = TFNumberBox(suffix=" px")

        self.width = TFNumberBox(suffix=" px")
        self.height = TFNumberBox(suffix=" px")

        self.rotation = TFNumberBox(suffix="°")

        self.opacity = TFNumberBox()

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

        transform_layout.addWidget(self._pair_card(
            "Positie", (("X", self.pos_x), ("Y", self.pos_y))
        ))
        size_card = self._pair_card(
            "Grootte", (("Breedte", self.width), ("Hoogte", self.height))
        )
        self.aspect_chip = TFStatusChip("Verhouding vrij", tone="neutral")
        size_card.layout().addWidget(self.aspect_chip)
        transform_layout.addWidget(size_card)
        transform_layout.addWidget(self._value_card("Rotatie", self.rotation))
        appearance = TFCard()
        appearance_layout = QVBoxLayout(appearance)
        appearance_layout.setContentsMargins(10, 8, 10, 10)
        appearance_layout.setSpacing(7)
        appearance_layout.addWidget(TFLabel("Weergave", muted=True))
        appearance_layout.addWidget(TFLabel("Dekking", muted=True))
        appearance_layout.addWidget(self.opacity)
        state_row = QHBoxLayout()
        self.blend = TFDropdown()
        for label, value in (
            ("Normaal", "normal"), ("Vermenigvuldigen", "multiply"),
            ("Bleken", "screen"), ("Bedekken", "overlay"),
        ):
            self.blend.addItem(label, value)
        self.visibility_chip = TFStatusChip("Zichtbaar", tone="neutral")
        self.lock_chip = TFStatusChip("Bewerkbaar", tone="neutral")
        appearance_layout.addWidget(self.blend)
        state_row.addWidget(self.visibility_chip)
        state_row.addWidget(self.lock_chip)
        appearance_layout.addLayout(state_row)
        transform_layout.addWidget(appearance)

        layout.addWidget(self.transform_group)
        self.transform_group.hide()

        layout.addStretch()
        self.opacity.editingFinished.connect(
            lambda: self._opacity_changed(self.opacity.value())
        )
        self.blend.currentIndexChanged.connect(self._blend_changed)

    @staticmethod
    def _pair_card(title, fields):
        card = TFCard()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 10)
        layout.setSpacing(6)
        layout.addWidget(TFLabel(title, muted=True))
        values = QHBoxLayout()
        values.setSpacing(7)
        for label, widget in fields:
            column = QVBoxLayout()
            column.setSpacing(3)
            column.addWidget(TFLabel(label, muted=True))
            column.addWidget(widget)
            values.addLayout(column)
        layout.addLayout(values)
        return card

    @staticmethod
    def _value_card(title, widget):
        card = TFCard()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 10)
        layout.setSpacing(5)
        layout.addWidget(TFLabel(title, muted=True))
        layout.addWidget(widget)
        return card

    # ----------------------------------------------------
    # Update
    # ----------------------------------------------------

    def set_item(self, item):

        self._updating = True

        if item is None or not hasattr(item, "position"):
            self.transform_group.hide()
            self.empty_label.show()
            self._updating = False
            return

        self.empty_label.hide()
        self.transform_group.show()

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
        blend_index = self.blend.findData(getattr(item, "blend_mode", "normal"))
        self.blend.setCurrentIndex(max(0, blend_index))
        self.visibility_chip.setText("Zichtbaar" if item.visible else "Verborgen")
        self.lock_chip.setText("Vergrendeld" if item.locked else "Bewerkbaar")
        self._updating = False

    def _opacity_changed(self, value):
        if not self._updating:
            self.opacityChanged.emit(float(value))

    def _blend_changed(self, index):
        if not self._updating and index >= 0:
            self.blendModeChanged.emit(self.blend.itemData(index))
