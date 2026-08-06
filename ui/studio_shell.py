from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSplitter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)
from ui.components import TFCard, TFDocumentTab, TFPanel, TFStatusChip, TFToolbar


class ContextBar(TFToolbar):
    zoomInRequested = Signal()
    zoomOutRequested = Signal()
    fitRequested = Signal()
    actualSizeRequested = Signal()

    TOOL_LABELS = {
        "move": "Verplaatsen",
        "selection": "Selecteren",
        "paint": "Penseel",
        "eraser": "Gum",
        "fill": "Vullen",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ContextToolBar")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 7, 12, 7)
        layout.setSpacing(9)
        caption = QLabel("Gereedschap:")
        caption.setObjectName("ContextCaption")
        self.active_tool = TFStatusChip("Selecteren")
        self.active_tool.setObjectName("ContextActiveTool")
        layout.addWidget(caption)
        layout.addWidget(self.active_tool)
        layout.addStretch()
        for text, tooltip, signal in (
            ("−", "Uitzoomen (Ctrl+-)", self.zoomOutRequested),
            ("100%", "Werkelijke grootte (Ctrl+1)", self.actualSizeRequested),
            ("+", "Inzoomen (Ctrl++)", self.zoomInRequested),
            ("Passend", "Canvas passend in venster (Ctrl+0)", self.fitRequested),
        ):
            button = QToolButton(self)
            button.setText(text)
            button.setToolTip(tooltip)
            button.clicked.connect(signal)
            layout.addWidget(button)

    def set_tool(self, name):
        self.active_tool.setText(self.TOOL_LABELS.get(name, name.title()))


class DocumentTabs(TFDocumentTab):
    """Presentation-only document strip, ready for a future tab model."""

    def __init__(self, parent=None):
        super().__init__("Naamloos.tfs", parent)
        self.setObjectName("DocumentBar")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 5, 10, 5)
        self.document_title = QLabel("Naamloos.tfs")
        self.document_title.setObjectName("DocumentTitle")
        layout.addWidget(self.document_title)
        layout.addStretch()
        close_hint = QLabel("×")
        close_hint.setObjectName("DocumentCloseHint")
        layout.addWidget(close_hint)


class CanvasHost(TFCard):
    """Positions document navigation and the externally owned canvas widget."""

    def __init__(self, canvas_container, parent=None):
        super().__init__(parent)
        self.setObjectName("DocumentArea")
        self.tabs = DocumentTabs(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.tabs)
        layout.addWidget(canvas_container, 1)


class InspectorDock(TFPanel):
    """Resizable host for independently replaceable inspector panels."""

    def __init__(self, properties, layers, parent=None):
        super().__init__(parent)
        self.setObjectName("RightInspector")
        self.setMinimumWidth(286)
        self.setMaximumWidth(360)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        split = QSplitter(Qt.Orientation.Vertical, self)
        split.setObjectName("InspectorSplitter")
        split.addWidget(properties)
        split.addWidget(layers)
        split.setSizes([440, 360])
        split.setCollapsible(0, False)
        split.setCollapsible(1, False)
        layout.addWidget(split)
        self.splitter = split


class LeftToolDock(TFPanel):
    """Stable left rail for tools and contextual colour controls."""

    def __init__(self, toolbar, color_panel=None, parent=None):
        super().__init__(parent)
        self.setObjectName("LeftToolDock")
        self.setFixedWidth(154)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addWidget(toolbar, 1)
        if color_panel is not None:
            layout.addWidget(color_panel)


class StudioShell(QWidget):
    """Pure UI composition shell; contains no editor or project decisions."""

    def __init__(self, toolbar, canvas_container, properties, layers, color_panel=None, parent=None):
        super().__init__(parent)
        self.setObjectName("StudioShell")
        self.toolbar = toolbar
        self.context_bar = ContextBar(self)
        self.left_tool_dock = LeftToolDock(toolbar, color_panel, self)
        self.canvas_host = CanvasHost(canvas_container, self)
        self.inspector_dock = InspectorDock(properties, layers, self)
        self._build()
        self._style()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self.context_bar)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(10)
        body.addWidget(self.left_tool_dock)

        body.addWidget(self.canvas_host, 1)
        body.addWidget(self.inspector_dock)
        root.addLayout(body, 1)

    def _style(self):
        self.setStyleSheet("""
            #StudioShell { background: #101214; }
            #ContextToolBar { background: #17191c; border-bottom: 1px solid #302b1d; }
            #ContextCaption { color: #8e949c; }
            #ContextActiveTool { color: #f1d47c; font-weight: 600; }
            #ContextToolBar QToolButton { min-height: 25px; padding: 2px 9px; border: 1px solid #34373d; border-radius: 5px; background: #202329; }
            #ContextToolBar QToolButton:hover { border-color: #b99124; background: #292a27; }
            #DocumentArea { background: #181a1e; border: 1px solid #282b30; border-radius: 7px; }
            #DocumentBar { background: #15171a; border-bottom: 1px solid #2b2e33; border-top-left-radius: 7px; border-top-right-radius: 7px; }
            #DocumentTitle { color: #ece7d9; font-weight: 600; }
            #DocumentCloseHint { color: #8d9299; font-size: 15px; }
            #RightInspector { background: #141619; border-left: 1px solid #2d2f34; }
            #LeftToolDock { background: #141619; border: none; border-right: 1px solid #292d32; }
            #InspectorSplitter::handle { height: 8px; background: #101214; }
        """)
