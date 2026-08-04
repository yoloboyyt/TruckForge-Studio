from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QEasingCurve, QSize, Qt, QVariantAnimation, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QComboBox, QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QToolButton, QWidget

from ui.icons import IconLibrary


@dataclass(frozen=True, slots=True)
class ToolSpec:
    name: str
    icon: str
    label: str
    description: str
    shortcut: str = ""
    checkable: bool = False
    wide: bool = False


TOOLS = (
    ToolSpec("asset_browser", "folder", "Asset Browser", "Open of sluit de Asset Browser", "Ctrl+Shift+A", True, True),
    ToolSpec("selection", "cursor", "Selecteren", "Selecteer één of meerdere lagen", "V", True),
    ToolSpec("move", "move", "Verplaatsen", "Verplaats de geselecteerde laag", "M", True),
    ToolSpec("scale", "scale", "Schalen", "Schaal met de acht selectiepunten", "S", True),
    ToolSpec("rotate", "rotate", "Draaien", "Draai met het ronde selectiepunt", "R", True),
    ToolSpec("paint", "brush", "Penseel", "Teken met de primaire of secundaire kleur", "B", True),
    ToolSpec("fill", "fill", "Vullen", "Vul een aaneengesloten kleurvlak", "F", True),
    ToolSpec("eraser", "eraser", "Gum", "Maak pixels transparant", "E", True),
    ToolSpec("open", "open", "Openen", "Open een afbeelding als nieuwe laag", "Ctrl+O"),
    ToolSpec("save", "save", "Opslaan", "Sla het huidige project op", "Ctrl+S"),
    ToolSpec("ai", "robot", "AI Builder", "Open of sluit de AI Builder", "Ctrl+Alt+A", True),
)


class AnimatedToolButton(QToolButton):
    descriptionRequested = Signal(str)

    def __init__(self, description: str, parent=None):
        super().__init__(parent)
        self.description = description
        self.effect = QGraphicsOpacityEffect(self); self.effect.setOpacity(.9); self.setGraphicsEffect(self.effect)
        self.animation = QVariantAnimation(self)
        self.animation.setDuration(120)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(lambda value: self.effect.setOpacity(float(value)))

    def _animate(self, end):
        self.animation.stop(); self.animation.setStartValue(self.effect.opacity()); self.animation.setEndValue(end); self.animation.start()

    def enterEvent(self, event):
        self._animate(1.0); self.descriptionRequested.emit(self.description); super().enterEvent(event)

    def leaveEvent(self, event):
        self._animate(.9); self.descriptionRequested.emit(""); super().leaveEvent(event)


class ToolBar(QWidget):
    toolChanged = Signal(str)
    descriptionChanged = Signal(str)
    gameChanged = Signal(object)

    def __init__(self, theme="dark"):
        super().__init__()
        self.setObjectName("TopToolBar")
        self.icons = IconLibrary(theme)
        self.buttons = {}
        self.shortcuts = []
        self._build()
        self.highlight("selection")

    def _build(self):
        layout = QHBoxLayout(self); layout.setContentsMargins(8, 6, 8, 6); layout.setSpacing(6)
        layout.addWidget(QLabel("Game:"))
        self.game_selector = QComboBox()
        self.game_selector.addItem("Select", None)
        self.game_selector.addItem("Euro Truck Simulator 2", "ETS2")
        self.game_selector.addItem("American Truck Simulator", "ATS")
        self.game_selector.setMinimumWidth(220)
        self.game_selector.currentIndexChanged.connect(
            lambda: self.gameChanged.emit(self.game_selector.currentData())
        )
        layout.addWidget(self.game_selector)
        self._separator(layout)
        for index, spec in enumerate(TOOLS):
            if index in (1, 8, 10): self._separator(layout)
            button = AnimatedToolButton(spec.description, self)
            button.setIcon(self.icons.icon(spec.icon)); button.setIconSize(QSize(24, 24))
            button.setText(spec.label if spec.wide else "")
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon if spec.wide else Qt.ToolButtonStyle.ToolButtonIconOnly)
            button.setFixedSize(166 if spec.wide else 40, 38); button.setCheckable(spec.checkable)
            shortcut_text = QKeySequence(spec.shortcut).toString(QKeySequence.SequenceFormat.NativeText) if spec.shortcut else ""
            button.setToolTip(f"<b>{spec.label}</b><br>{spec.description}" + (f"<br><small>Sneltoets: {shortcut_text}</small>" if shortcut_text else ""))
            button.setAccessibleName(spec.label); button.setAccessibleDescription(spec.description)
            button.clicked.connect(lambda checked=False, name=spec.name: self.button_clicked(name))
            button.descriptionRequested.connect(self.descriptionChanged)
            layout.addWidget(button); self.buttons[spec.name] = button
            if spec.shortcut:
                shortcut = QShortcut(QKeySequence(spec.shortcut), self)
                shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
                shortcut.activated.connect(lambda name=spec.name: self.button_clicked(name))
                self.shortcuts.append(shortcut)
        layout.addStretch()

    def set_game(self, game):
        index = self.game_selector.findData(game)
        self.game_selector.setCurrentIndex(index if index >= 0 else 0)

    @staticmethod
    def _separator(layout):
        separator=QFrame(); separator.setFrameShape(QFrame.Shape.VLine); separator.setStyleSheet("color:#555;"); layout.addWidget(separator)

    def button_clicked(self, name):
        if name not in ("asset_browser", "ai", "open", "save"):
            self.highlight(name)
        self.toolChanged.emit(name)

    def set_panel_active(self, name, active):
        button = self.buttons.get(name)
        if button: button.setChecked(active)

    def highlight(self, active_tool):
        for name in ("selection", "move", "scale", "rotate", "paint", "fill", "eraser"):
            self.buttons[name].setChecked(name == active_tool)
