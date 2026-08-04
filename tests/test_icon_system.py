import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from ui.icons import IconLibrary
from ui.toolbar import TOOLS, ToolBar


class IconSystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_every_toolbar_action_has_all_visual_states(self):
        toolbar = ToolBar()
        for spec in TOOLS:
            icon = toolbar.buttons[spec.name].icon()
            self.assertFalse(icon.isNull(), spec.name)
            for mode, state in ((QIcon.Mode.Normal, QIcon.State.Off), (QIcon.Mode.Active, QIcon.State.Off), (QIcon.Mode.Normal, QIcon.State.On), (QIcon.Mode.Disabled, QIcon.State.Off)):
                self.assertFalse(icon.pixmap(24, 24, mode, state).isNull(), spec.name)

    def test_tooltips_are_generated_from_action_specs(self):
        toolbar = ToolBar()
        for spec in TOOLS:
            tooltip = toolbar.buttons[spec.name].toolTip()
            self.assertIn(spec.label, tooltip)
            self.assertIn(spec.description, tooltip)
            if spec.shortcut:
                self.assertIn("Sneltoets", tooltip)

    def test_light_and_dark_palettes_are_supported(self):
        for theme in ("light", "dark"):
            self.assertFalse(IconLibrary(theme).icon("save").isNull())


if __name__ == "__main__": unittest.main()
