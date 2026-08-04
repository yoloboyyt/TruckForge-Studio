from enum import Enum

from PySide6.QtCore import QPointF


# =====================================================
# Transform Mode
# =====================================================

class TransformMode(Enum):

    NONE = 0
    MOVE = 1
    SCALE = 2
    ROTATE = 3


# =====================================================
# Transform Manager
# =====================================================

class TransformManager:

    def __init__(self):

        self.snap_enabled = True

        self.grid_size = 50

        self.reset()

    # =================================================
    # Reset
    # =================================================

    def reset(self):

        self.mode = TransformMode.NONE

        self.active = False

        self.item = None

        self.handle = None

        self.start_mouse = QPointF()

        self.start_pos = QPointF()

        self.start_width = 0.0

        self.start_height = 0.0

        self.start_rotation = 0.0
    # =================================================
    # Begin Move
    # =================================================

    def begin_move(
        self,
        item,
        mouse,
    ):

        self.reset()

        self.mode = TransformMode.MOVE

        self.item = item

        self.start_mouse = QPointF(mouse)

        self.start_pos = QPointF(
            item.pos()
        )

        self.active = True

    # =================================================
    # Begin Scale
    # =================================================

    def begin_scale(
        self,
        item,
        handle,
        mouse,
    ):

        self.reset()

        self.mode = TransformMode.SCALE

        self.item = item

        self.handle = handle

        self.start_mouse = QPointF(mouse)

        self.start_pos = QPointF(
            item.pos()
        )

        self.start_width = float(
            item.current_width()
        )

        self.start_height = float(
            item.current_height()
        )

        self.active = True

    # =================================================
    # Begin Rotate
    # =================================================

    def begin_rotate(
        self,
        item,
        mouse,
    ):

        self.reset()

        self.mode = TransformMode.ROTATE

        self.item = item

        self.start_mouse = QPointF(mouse)

        self.start_rotation = float(
            item.rotation_value()
        )

        self.active = True
    # =================================================
    # End Transform
    # =================================================

    def end(self):

        self.reset()

    # =================================================
    # Snap To Grid
    # =================================================

    def snap(self, value):

        if not self.snap_enabled:
            return value

        return (
            round(
                value / self.grid_size
            )
            * self.grid_size
        )

    # =================================================
    # Helpers
    # =================================================

    def is_active(self):

        return self.active

    # -------------------------------------------------

    def current_mode(self):

        return self.mode

    # -------------------------------------------------

    def current_item(self):

        return self.item

    # -------------------------------------------------

    def current_handle(self):

        return self.handle

    # -------------------------------------------------

    def current_mouse(self):

        return QPointF(
            self.start_mouse
        )

    # -------------------------------------------------

    def current_position(self):

        return QPointF(
            self.start_pos
        )

    # -------------------------------------------------

    def current_size(self):

        return (
            self.start_width,
            self.start_height,
        )

    # -------------------------------------------------

    def current_rotation(self):

        return self.start_rotation
