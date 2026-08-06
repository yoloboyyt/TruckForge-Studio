from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QEasingCurve, QSize, Qt, QVariantAnimation, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsOpacityEffect,
    QLabel,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from ui.icons import IconLibrary
from ui.components import TFSeparator, TFToolButton, TFToolbar, TFTitle


@dataclass(frozen=True, slots=True)
class ToolSpec:
    name: str
    icon: str
    label: str
    description: str
    shortcut: str
    checkable: bool = True


# Only production-ready canvas tools belong in the permanent tool rail.
TOOLS = (
    ToolSpec("move", "move", "Verplaatsen", "Verplaats alle geselecteerde lagen", "V"),
    ToolSpec("selection", "cursor", "Selecteren", "Selecteer één of meerdere lagen", "S"),
    ToolSpec("paint", "brush", "Penseel", "Teken met de primaire of secundaire kleur", "B"),
    ToolSpec("eraser", "eraser", "Gum", "Maak pixels transparant", "E"),
    ToolSpec("fill", "fill", "Vullen", "Vul een aaneengesloten kleurvlak", "G"),
    ToolSpec("color_picker", "eyedropper", "Kleurkiezer", "Neem een kleur uit een laag over", "I"),
)

MENU_OWNED_SHORTCUTS = frozenset()


class AnimatedToolButton(TFToolButton):
    descriptionRequested = Signal(str)

    def __init__(self, description: str, parent=None):
        super().__init__(parent)
        self.description = description
        self.effect = QGraphicsOpacityEffect(self)
        self.effect.setOpacity(0.9)
        self.setGraphicsEffect(self.effect)
        self.animation = QVariantAnimation(self)
        self.animation.setDuration(120)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(
            lambda value: self.effect.setOpacity(float(value))
        )

    def _animate(self, end):
        self.animation.stop()
        self.animation.setStartValue(self.effect.opacity())
        self.animation.setEndValue(end)
        self.animation.start()

    def enterEvent(self, event):
        self._animate(1.0)
        self.descriptionRequested.emit(self.description)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animate(0.9)
        self.descriptionRequested.emit("")
        super().leaveEvent(event)


class ToolBar(TFToolbar):
    toolChanged = Signal(str)
    descriptionChanged = Signal(str)
    gameChanged = Signal(object)

    def __init__(self, theme="dark"):
        super().__init__()
        self.setObjectName("EditorToolBar")
        self.setFixedWidth(154)
        self.icons = IconLibrary(theme)
        self.buttons = {}
        self.shortcuts = []
        self._game = None
        self._build()
        self.setStyleSheet("""
            #EditorToolBar { background: #17191d; border-right: 1px solid #343434; }
            #ToolRailTitle { color: #d4af37; font-size: 11px; font-weight: 600; padding: 4px 6px 8px 6px; }
            QToolButton { border: 1px solid transparent; border-radius: 5px; background: transparent; padding: 4px 8px; text-align: left; }
            QToolButton:hover { background: #282c32; border-color: #454b54; }
            QToolButton:checked { background: #3b3010; border-color: #d4af37; color: #f3dda0; }
        """)
        self.highlight("selection")

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 10, 8, 10)
        layout.setSpacing(5)
        title = TFTitle("Gereedschap")
        title.setObjectName("ToolRailTitle")
        layout.addWidget(title)

        for index, spec in enumerate(TOOLS):
            if index == 2:
                separator = TFSeparator()
                layout.addWidget(separator)
            button = AnimatedToolButton(spec.description, self)
            button.setObjectName(f"ToolButton_{spec.name}")
            button.setIcon(self.icons.icon(spec.icon))
            button.setIconSize(QSize(25, 25))
            button.setText(spec.label)
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
            button.setFixedHeight(42)
            button.setCheckable(spec.checkable)
            shortcut_text = QKeySequence(spec.shortcut).toString(
                QKeySequence.SequenceFormat.NativeText
            )
            button.setToolTip(
                f"<b>{spec.label}</b><br>{spec.description}"
                f"<br><small>Sneltoets: {shortcut_text}</small>"
            )
            button.setAccessibleName(spec.label)
            button.setAccessibleDescription(spec.description)
            button.clicked.connect(
                lambda checked=False, name=spec.name: self.button_clicked(name)
            )
            button.descriptionRequested.connect(self.descriptionChanged)
            layout.addWidget(button)
            self.buttons[spec.name] = button

            shortcut = QShortcut(QKeySequence(spec.shortcut), self)
            shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
            shortcut.activated.connect(
                lambda name=spec.name: self.button_clicked(name)
            )
            self.shortcuts.append(shortcut)

        layout.addStretch()
        # Compatibility for diagnostics/tests; active state is displayed by the
        # checked tool button and status bar in the vertical design.
        self.active_tool_label = QLabel()
        self.active_tool_label.hide()

    def set_game(self, game):
        self._game = game

    def button_clicked(self, name):
        self.highlight(name)
        self.toolChanged.emit(name)

    def set_panel_active(self, name, active):
        button = self.buttons.get(name)
        if button:
            button.setChecked(active)

    def highlight(self, active_tool):
        for name, button in self.buttons.items():
            button.setChecked(name == active_tool)
        spec = next((item for item in TOOLS if item.name == active_tool), None)
        if spec:
            self.active_tool_label.setText(f"Actieve tool: {spec.label}")
