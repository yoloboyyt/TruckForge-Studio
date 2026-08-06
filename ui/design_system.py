"""TruckForge UI 2.0 visual tokens and application stylesheet."""

COLORS = {
    "window": "#0d0f11", "surface": "#15171a", "surface_raised": "#1b1e22",
    "surface_hover": "#25292f", "border": "#2b2f35", "text": "#ece8dd",
    "text_muted": "#90969f", "gold": "#d4af37", "gold_hover": "#edca5c",
    "gold_surface": "#3a3014", "danger": "#df6b6b",
}


def studio_stylesheet():
    return """
    QMainWindow, QWidget { background: #0d0f11; color: #ece8dd; font-family: "Segoe UI Variable", "Segoe UI"; font-size: 10pt; }
    QMenuBar { background: #0f1113; border-bottom: 1px solid #24272c; padding: 4px 8px; }
    QMenuBar::item { padding: 7px 11px; border-radius: 5px; }
    QMenuBar::item:selected { background: #272510; color: #edca5c; }
    QMenu { background: #181a1e; border: 1px solid #34383f; padding: 6px; }
    QMenu::item { padding: 7px 28px 7px 10px; border-radius: 4px; }
    QMenu::item:selected { background: #3a3014; color: #f3d77b; }
    QMenu::separator { height: 1px; background: #30343a; margin: 5px 8px; }
    QLabel { background: transparent; }
    #TFPanel { background: #141619; border: 1px solid #292d33; border-radius: 9px; }
    #TFCard { background: #191c20; border: 1px solid #30343a; border-radius: 8px; }
    #TFTitle { color: #f2eee2; font-size: 12pt; font-weight: 650; padding: 2px 0; }
    #TFLabel { color: #d4d7dc; }
    #TFMutedLabel { color: #858c95; }
    #TFStatusChip { color: #e8d28a; background: #342c15; border: 1px solid #6c5920; border-radius: 9px; padding: 2px 8px; }
    #TFStatusChip[tone="neutral"] { color: #b6bbc2; background: #22262b; border-color: #3a3f47; }
    #TFIconButton { min-width: 30px; min-height: 28px; padding: 2px; }
    #TFToolButton { min-height: 34px; text-align: left; padding: 4px 9px; }
    #TFSeparator { color: #30343a; background: #30343a; max-height: 1px; }
    #TFDocumentTab { background: #202329; border-color: #4c4326; border-bottom: 2px solid #d4af37; }
    #TFLayerRow { background: transparent; }
    #TFLayerThumbnail { background: #262a30; border: 1px solid #454a52; border-radius: 5px; }
    #TFLayerName { color: #f0ead8; font-weight: 600; }
    QGroupBox { background: #17191d; border: 1px solid #2d3137; border-radius: 8px; margin-top: 15px; padding: 16px 10px 10px; font-weight: 600; }
    QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #e7d69a; }
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox { min-height: 27px; background: #101215; border: 1px solid #343941; border-radius: 5px; padding: 2px 7px; selection-background-color: #66551d; }
    QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover { border-color: #6d6239; }
    QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus { border-color: #d4af37; }
    QPushButton, QToolButton { background: #1c1f24; border: 1px solid #34383f; border-radius: 6px; padding: 5px 9px; }
    QPushButton:hover, QToolButton:hover { background: #262a30; border-color: #8d762f; }
    QPushButton:pressed, QToolButton:pressed { background: #3a3014; }
    QToolButton:checked { background: #3a3014; border-color: #d4af37; color: #edca5c; }
    QScrollBar:vertical { width: 10px; background: transparent; margin: 2px; }
    QScrollBar::handle:vertical { background: #41464e; min-height: 28px; border-radius: 4px; }
    QScrollBar::handle:vertical:hover { background: #5b626d; }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
    QStatusBar { background: #101214; border-top: 1px solid #292d32; color: #aeb3ba; min-height: 24px; }
    #StudioStatusBar { padding: 1px 7px; }
    #StatusActivity { color: #b2b7be; padding-left: 5px; }
    #StatusMetrics { background: transparent; }
    QToolTip { background: #22252a; color: #f1eee5; border: 1px solid #8d762f; padding: 5px; }
    """
