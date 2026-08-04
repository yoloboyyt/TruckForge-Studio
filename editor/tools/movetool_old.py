from PySide6.QtCore import Qt, QPointF

from .tool import Tool

from editor.core.handles import (
    ResizeHandle,
    RotateHandle,
)


class MoveTool(Tool):

    name = "Move"

    # -------------------------------------------------
    # Constructor
    # -------------------------------------------------

    def __init__(self):

        super().__init__()

        self.dragging = False

    # -------------------------------------------------
    # Mouse Press
    # -------------------------------------------------

    def mouse_press(self, canvas, event):

        scene_pos = canvas.mapToScene(
            event.position().toPoint()
        )

        # Niet verplaatsen als op een handle wordt geklikt

        for obj in canvas.scene.items(scene_pos):

            if isinstance(
                obj,
                (
                    ResizeHandle,
                    RotateHandle,
                ),
            ):
                return

        item = canvas.selected_item()

        if item is None:
            return

        if item not in canvas.scene.items(scene_pos):
            return

        canvas.transform.begin_move(
            item,
            scene_pos,
        )

        self.dragging = True

    # -------------------------------------------------
    # Mouse Move
    # -------------------------------------------------

    def mouse_move(self, canvas, event):

        if not self.dragging:
            return

        t = canvas.transform

        if not t.active:
            return

        current = canvas.mapToScene(
            event.position().toPoint()
        )

        delta = current - t.start_mouse

        new_pos = QPointF(
            t.start_pos + delta
        )

        # ----------------------------------------
        # Snap To Grid
        # ----------------------------------------

        if (
            t.snap_enabled
            and not (
                event.modifiers()
                & Qt.KeyboardModifier.ControlModifier
            )
        ):

            new_pos.setX(
                t.snap(new_pos.x())
            )

            new_pos.setY(
                t.snap(new_pos.y())
            )

        # ----------------------------------------
        # Apply
        # ----------------------------------------

        t.item.setPos(new_pos)

        canvas.update_handles()

        canvas.viewport().update()

    # -------------------------------------------------
    # Mouse Release
    # -------------------------------------------------

    def mouse_release(self, canvas, event):

        if not self.dragging:
            return

        self.dragging = False

        canvas.transform.end()

        canvas.update_handles()
