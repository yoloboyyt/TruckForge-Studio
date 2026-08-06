from PySide6.QtCore import QPointF, QRectF, Qt

from editor.tools.tool import Tool


class SelectionTool(Tool):
    """Select layers by click or marquee without owning selection state."""

    def __init__(self, context):
        super().__init__(context)
        self._marquee_start = None
        self._marquee_modifiers = Qt.KeyboardModifier.NoModifier
        self._marquee_moved = False
        self._marquee_canvas = None

    def mouse_press(self, event, canvas):
        layer = canvas.layer_at(event.position().toPoint())
        modifiers = event.modifiers()
        if layer is None:
            self._marquee_start = canvas.viewport.mapToScene(event.position().toPoint())
            self._marquee_canvas = canvas
            self._marquee_modifiers = modifiers
            self._marquee_moved = False
            canvas.begin_selection_box(self._marquee_start)
            if not modifiers & (
                Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier
            ):
                canvas.clear_selection()
        else:
            control = bool(modifiers & Qt.KeyboardModifier.ControlModifier)
            append = control or bool(modifiers & Qt.KeyboardModifier.ShiftModifier)
            canvas.select_item(layer, append=append, toggle=control)

    def mouse_move(self, event, canvas):
        if self._marquee_start is None:
            return
        current = canvas.viewport.mapToScene(event.position().toPoint())
        rect = QRectF(self._marquee_start, current).normalized()
        self._marquee_moved = rect.width() >= 3 or rect.height() >= 3
        canvas.update_selection_box(rect)

    def mouse_release(self, event, canvas):
        if self._marquee_start is None:
            return
        current = canvas.viewport.mapToScene(event.position().toPoint())
        rect = QRectF(self._marquee_start, current).normalized()
        canvas.end_selection_box()
        if self._marquee_moved:
            layers = canvas.layers_in_rect(rect)
            if self._marquee_modifiers & Qt.KeyboardModifier.ControlModifier:
                for layer in layers:
                    canvas.select_item(layer, append=True, toggle=True)
            elif self._marquee_modifiers & Qt.KeyboardModifier.ShiftModifier:
                canvas.select_layers((*canvas.selected_layers(), *layers))
            else:
                canvas.select_layers(layers)
        self._reset_marquee()

    def deactivate(self):
        if self._marquee_canvas is not None:
            self._marquee_canvas.end_selection_box()
        self._reset_marquee()
        super().deactivate()

    def _reset_marquee(self):
        self._marquee_start = None
        self._marquee_modifiers = Qt.KeyboardModifier.NoModifier
        self._marquee_moved = False
        self._marquee_canvas = None
