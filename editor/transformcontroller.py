from editor.core.handles import HandleType


class TransformController:

    def __init__(self):

        self.item = None
        self.handle = None

        self.start_scene_pos = None
        self.start_item_pos = None

        self.start_width = 0
        self.start_height = 0

    # -------------------------------------------------
    # start
    # -------------------------------------------------

    def begin(self, item, handle, scene_pos):

        self.item = item
        self.handle = handle

        self.start_scene_pos = scene_pos
        self.start_item_pos = item.pos()

        self.start_width = item.current_width()
        self.start_height = item.current_height()

    # -------------------------------------------------
    # Update
    # -------------------------------------------------

    def update(self, scene_pos, keep_ratio=False):

        if self.item is None:
            return

        dx = scene_pos.x() - self.start_scene_pos.x()
        dy = scene_pos.y() - self.start_scene_pos.y()

        width = self.start_width
        height = self.start_height

        x = self.start_item_pos.x()
        y = self.start_item_pos.y()

        # ---------- Right ----------
        if self.handle.handle_type in (
            HandleType.RIGHT,
            HandleType.TOP_RIGHT,
            HandleType.BOTTOM_RIGHT,
        ):
            width += dx

        # ---------- Left ----------
        elif self.handle.handle_type in (
            HandleType.LEFT,
            HandleType.TOP_LEFT,
            HandleType.BOTTOM_LEFT,
        ):
            width -= dx
            x += dx

        # ---------- Down ----------
        if self.handle.handle_type in (
            HandleType.BOTTOM,
            HandleType.BOTTOM_LEFT,
            HandleType.BOTTOM_RIGHT,
        ):
            height += dy

        # ---------- Under ----------
        elif self.handle.handle_type in (
            HandleType.TOP,
            HandleType.TOP_LEFT,
            HandleType.TOP_RIGHT,
        ):
            height -= dy
            y += dy

        width = max(width, 10)
        height = max(height, 10)

        self.item.setPos(x, y)

        if keep_ratio:
            self.item.resize_keep_ratio(width)
        else:
            self.item.resize_to(width, height)

    # -------------------------------------------------
    # End
    # -------------------------------------------------

    def end(self):

        self.item = None
        self.handle = None
        self.start_scene_pos = None
        self.start_item_pos = None
