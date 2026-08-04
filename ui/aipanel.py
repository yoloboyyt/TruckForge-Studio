from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QComboBox, QDoubleSpinBox, QFormLayout, QGroupBox, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QProgressBar, QPushButton, QRadioButton, QSpinBox,
    QVBoxLayout, QWidget,
)

from ai.providers.base import GenerationRequest
from ets2.database.repository import TemplateRepository


class AIPanel(QWidget):
    generateRequested = Signal(object)

    def __init__(self, repository: TemplateRepository | None = None, providers=("local",)):
        super().__init__()
        self.repository = repository or TemplateRepository()
        self.providers = tuple(providers)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        target_box = QGroupBox("Voertuig")
        target_row = QHBoxLayout(target_box)
        self.truck_radio = QRadioButton("Truck")
        self.trailer_radio = QRadioButton("Trailer")
        self.both_radio = QRadioButton("Truck + Trailer")
        self.truck_radio.setChecked(True)
        for radio in (self.truck_radio, self.trailer_radio, self.both_radio):
            target_row.addWidget(radio); radio.toggled.connect(self.refresh_templates)
        layout.addWidget(target_box)

        form = QFormLayout()
        self.template_box = QComboBox()
        self.prompt = QLineEdit(); self.prompt.setPlaceholderText("Maak een zwarte Scania S met gouden striping.")
        self.negative_prompt = QLineEdit(); self.negative_prompt.setPlaceholderText("wazig, vervormd, lage kwaliteit")
        self.style = QComboBox(); self.style.addItems(["Realistisch", "Racing", "Corporate", "Retro", "Minimalistisch", "Airbrush"])
        self.seed = QSpinBox(); self.seed.setRange(0, 2_147_483_647)
        self.steps = QSpinBox(); self.steps.setRange(1, 150); self.steps.setValue(30)
        self.cfg = QDoubleSpinBox(); self.cfg.setRange(1, 30); self.cfg.setValue(7); self.cfg.setSingleStep(.5)
        self.model = QComboBox(); self.model.addItems(["local-preview", "OpenAI (configuratie vereist)"])
        self.provider = QComboBox(); self.provider.addItems(self.providers)
        self.width = QSpinBox(); self.width.setRange(256, 4096); self.width.setSingleStep(64); self.width.setValue(1024)
        self.height = QSpinBox(); self.height.setRange(256, 4096); self.height.setSingleStep(64); self.height.setValue(1024)
        for label, widget in (("Template", self.template_box), ("Prompt", self.prompt), ("Negative prompt", self.negative_prompt), ("Stijl", self.style), ("Provider", self.provider), ("Model", self.model), ("Seed", self.seed), ("Steps", self.steps), ("CFG", self.cfg), ("Breedte", self.width), ("Hoogte", self.height)):
            form.addRow(label, widget)
        layout.addLayout(form)
        self.generate_button = QPushButton("Genereren")
        self.generate_button.setStyleSheet("background:#b08d2f;color:#111;font-weight:bold;padding:8px;")
        self.generate_button.clicked.connect(self._request)
        layout.addWidget(self.generate_button)
        self.preview = QLabel("AI-preview")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter); self.preview.setMinimumHeight(220)
        self.preview.setStyleSheet("background:#171717;border:1px solid #555;")
        layout.addWidget(self.preview)
        self.progress = QProgressBar(); self.progress.setRange(0, 100); layout.addWidget(self.progress)
        self.status = QLabel("Gereed"); layout.addWidget(self.status)
        layout.addWidget(QLabel("Geschiedenis"))
        self.history = QListWidget(); self.history.setMaximumHeight(120); layout.addWidget(self.history)
        self.refresh_templates()

    def target(self):
        return "trailer" if self.trailer_radio.isChecked() else "both" if self.both_radio.isChecked() else "truck"

    def refresh_templates(self):
        self.template_box.clear()
        for entry in self.repository.templates(self.target()):
            self.template_box.addItem(entry.name, entry)

    def _request(self):
        if not self.prompt.text().strip():
            self.status.setText("Voer eerst een prompt in.")
            return
        self.progress.setValue(10); self.status.setText("Genereren...")
        self.generateRequested.emit(GenerationRequest(
            prompt=self.prompt.text().strip(), negative_prompt=self.negative_prompt.text().strip(),
            style=self.style.currentText(), seed=self.seed.value(), steps=self.steps.value(),
            cfg=self.cfg.value(), model="local-preview", target=self.target(),
            template_id=getattr(self.template_box.currentData(), "id", ""),
            provider=self.provider.currentText(), width=self.width.value(), height=self.height.value(),
        ))

    def show_result(self, image):
        pixmap = QPixmap.fromImage(image).scaled(self.preview.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.preview.setPixmap(pixmap); self.progress.setValue(100); self.status.setText("Generatie voltooid")
        self.history.insertItem(0, self.prompt.text().strip()[:80])

    def show_error(self, message):
        self.progress.setValue(0); self.status.setText(message)

    def select_template(self, vehicle_id):
        vehicle = self.repository.get(vehicle_id)
        if vehicle is not None:
            self.trailer_radio.setChecked(vehicle.kind == "trailer")
            self.truck_radio.setChecked(vehicle.kind == "truck")
        for index in range(self.template_box.count()):
            item = self.template_box.itemData(index)
            if item is not None and item.id == vehicle_id:
                self.template_box.setCurrentIndex(index)
                return

    def focus_prompt(self):
        self.prompt.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self.prompt.selectAll()
