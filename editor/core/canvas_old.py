from pathlib import Path

from PySide6.QtCore import (
    Qt,
    Signal,
)

from PySide6.QtGui import (
    QColor,
    QPainter,
    QPen,
    QPixmap,
)

from PySide6.QtWidgets import (
    QFileDialog,
    QGraphicsView,
)

# =====================================================
# Core
# =====================================================

from editor.core.scene import Scene
from editor.core.imageitem import ImageItem

# =====================================================
# Managers
# =====================================================

from editor.managers.selectionmanager import SelectionManager
from editor.managers.historymanager import HistoryManager
from editor.managers.layermanager import LayerManager
from editor.managers.toolmanager import ToolManager
from editor.managers.transformmanager import TransformManager


class Canvas(QGraphicsView):

    zoomChanged = Signal(float)

    GRID_SIZE = 50

    # =====================================================
    # Constructor
    # =====================================================

    def __init__(self):

        super().__init__()

        # -------------------------------------------------
        # Managers
        # -------------------------------------------------

        self.selection_manager = SelectionManager()

        self.history = HistoryManager()

        self.layers = LayerManager()

        self.tools = ToolManager()

        self.transform = TransformManager()

    # =====================================================
    # Project
    # =====================================================

    def new_project(self):

        """
        Start een volledig leeg project.
        """

        self.clear_scene()

        self.images.clear()

        self.current_item = None

        self.current_scale = 1.0

        self.selection_manager.clear()

        self.history.clear()

        self.viewport().update()

    # -----------------------------------------------------

    def clear_scene(self):

        """
        Verwijder alle items uit de scene.
        """

        self.scene.clear()

        self.images.clear()

        self.layers.clear()

        self.handles.clear()

        self.current_item = None

        self._template_item = None

        self.rotate_handle = None

    # -----------------------------------------------------

    def clear_canvas(self):

        """
        Alias voor new_project().
        """

        self.new_project()

        print("Canvas initialized")

    # =====================================================
    # Refresh
    # =====================================================

    def refresh(self):

        """
        Vernieuw de editor.
        """

        self.update_handles()

        self.viewport().update()

    # -----------------------------------------------------

    def repaint_canvas(self):

        """
        Forceer redraw.
        """

        self.viewport().update()

        # -------------------------------------------------
        # Scene
        # -------------------------------------------------

        self.scene = Scene(self)

        self.setScene(
            self.scene
        )

        # -------------------------------------------------
        # Project Data
        # -------------------------------------------------

        self.images = []

        self.current_item = None

        self.current_scale = 1.0

        self._template_item = None

        # -------------------------------------------------
        # Handles
        # -------------------------------------------------

        self.handles = []

        self.rotate_handle = None

        # -------------------------------------------------
        # View
        # -------------------------------------------------

        self.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        self.setRenderHint(
            QPainter.RenderHint.SmoothPixmapTransform
        )

        self.setViewportUpdateMode(
            QGraphicsView.ViewportUpdateMode.FullViewportUpdate
        )

        self.setTransformationAnchor(
            QGraphicsView.ViewportAnchor.AnchorUnderMouse
        )

        self.setResizeAnchor(
            QGraphicsView.ViewportAnchor.AnchorUnderMouse
        )

        self.setDragMode(
            QGraphicsView.DragMode.NoDrag
        )

        self.setBackgroundBrush(
            QColor("#20242C")
        )

        self.setAcceptDrops(True)

        # -------------------------------------------------
        # Signals
        # -------------------------------------------------

        self.selection_manager.selectionChanged.connect(
            self.update_handles
        )
    # =====================================================
    # Images
    # =====================================================

    def load_image(self, filename):

        """
        Laad een afbeelding vanaf schijf.
        """

        if not filename:
            return None

        pixmap = QPixmap(filename)

        if pixmap.isNull():
            return None

        return self.add_image(
            pixmap,
            Path(filename).name,
        )

    # -----------------------------------------------------

    def add_image(
        self,
        pixmap,
        name="Image",
    ):

        """
        Voeg een afbeelding toe aan de scene.
        """

        item = ImageItem(pixmap)

        item.layer_name = name

        item.display_name = name

        item.locked = False

        item.setPos(0, 0)

        self.scene.addItem(item)

        self.images.append(item)

        self.layers.add(item)

        self.select_item(item)

        self.fit_all()

        self.refresh()

        return item

    # -----------------------------------------------------

    def remove_selected(self):

        """
        Verwijder de geselecteerde afbeelding.
        """

        item = self.selected_item()

        if item is None:
            return

        self.scene.removeItem(item)

        if item in self.images:
            self.images.remove(item)

        self.layers.remove(item)

        self.selection_manager.clear()

        self.current_item = None

        self.refresh()

    # -----------------------------------------------------

    def remove_all(self):

        """
        Verwijder alle afbeeldingen.
        """

        self.new_project()

    # =====================================================
    # Helpers
    # =====================================================

    def image_count(self):

        return len(self.images)

    # -----------------------------------------------------

    def has_images(self):

        return self.image_count() > 0
    # =====================================================
    # Templates
    # =====================================================

    def load_template(self, truck):

        """
        Laad de UV-template van de geselecteerde truck.
        """

        if truck is None:
            return False

        path = Path(truck.uv_template)

        if not path.exists():

            print(f"Template niet gevonden: {path}")

            return False

        pixmap = QPixmap(str(path))

        if pixmap.isNull():

            print("Template kon niet geladen worden.")

            return False

        # Oude template verwijderen

        self.remove_template()

        # Nieuwe template toevoegen

        return self.add_template(
            pixmap,
            "UV Template",
        )

    # -----------------------------------------------------

    def add_template(
        self,
        pixmap,
        name="UV Template",
    ):

        """
        Voeg een UV-template toe als achtergrondlaag.
        """

        from PySide6.QtWidgets import QGraphicsPixmapItem

        item = QGraphicsPixmapItem(pixmap)

        item.display_name = name

        item.locked = True

        item.is_template = True

        item.setOpacity(0.30)

        item.setZValue(-9999)

        item.setFlag(
            item.GraphicsItemFlag.ItemIsSelectable,
            False,
        )

        item.setFlag(
            item.GraphicsItemFlag.ItemIsMovable,
            False,
        )

        self.scene.addItem(item)

        self.layers.add(item)

        self._template_item = item

        self.fitInView(
            item,
            Qt.KeepAspectRatio,
        )

        self.refresh()

        return True

    # -----------------------------------------------------

    def remove_template(self):

        """
        Verwijder de huidige UV-template.
        """

        if self._template_item is None:
            return

        self.scene.removeItem(
            self._template_item
        )

        self.layers.remove(
            self._template_item
        )

        self._template_item = None

    # -----------------------------------------------------

    def has_template(self):

        return self._template_item is not None
    # =====================================================
    # Selection
    # =====================================================

    def selected_item(self):

        """
        Geef het eerste geselecteerde item terug.
        """

        return self.selection_manager.first()

    # -----------------------------------------------------

    def selected_items(self):

        """
        Geef alle geselecteerde items terug.
        """

        return self.selection_manager.items

    # -----------------------------------------------------

    def has_selection(self):

        """
        Is er minimaal één item geselecteerd?
        """

        return self.selection_manager.count() > 0

    # -----------------------------------------------------

    def select_item(
        self,
        item,
        append=False,
    ):

        """
        Selecteer één item.
        """

        if item is None:
            return

        self.selection_manager.select(
            item,
            append=append,
        )

        self.current_item = item

        self.refresh()

    # -----------------------------------------------------

    def clear_selection(self):

        """
        Wis de huidige selectie.
        """

        self.selection_manager.clear()

        self.current_item = None

        self.refresh()

    # -----------------------------------------------------

    def select_all(self):

        """
        Selecteer alle afbeeldingen.
        """

        self.selection_manager.clear()

        for item in self.images:

            self.selection_manager.select(
                item,
                append=True,
            )

        self.refresh()

    # -----------------------------------------------------

    def invert_selection(self):

        """
        Draai de selectie om.
        """

        current = set(
            self.selection_manager.items
        )

        self.selection_manager.clear()

        for item in self.images:

            if item not in current:

                self.selection_manager.select(
                    item,
                    append=True,
                )

        self.refresh()
    # =====================================================
    # Handles
    # =====================================================

    def create_handles(self):

        """
        Maak alle resize- en rotate-handles aan.
        """

        from editor.core.handles import (
            ResizeHandle,
            RotateHandle,
            HandleType,
        )

        if self.handles:
            return

        order = [

            HandleType.TOP_LEFT,
            HandleType.TOP,
            HandleType.TOP_RIGHT,

            HandleType.LEFT,
            HandleType.RIGHT,

            HandleType.BOTTOM_LEFT,
            HandleType.BOTTOM,
            HandleType.BOTTOM_RIGHT,

        ]

        for handle_type in order:

            handle = ResizeHandle(handle_type)

            handle.hide()

            self.scene.addItem(handle)

            self.handles.append(handle)

        self.rotate_handle = RotateHandle(
            HandleType.ROTATE
        )

        self.rotate_handle.hide()

        self.scene.addItem(
            self.rotate_handle
        )

    # -----------------------------------------------------

    def hide_handles(self):

        """
        Verberg alle handles.
        """

        for handle in self.handles:

            handle.hide()

        if self.rotate_handle:

            self.rotate_handle.hide()

    # -----------------------------------------------------

    def clear_handles(self):

        """
        Verwijder alle handles uit de scene.
        """

        for handle in self.handles:

            if handle.scene():

                self.scene.removeItem(handle)

        self.handles.clear()

        if self.rotate_handle:

            if self.rotate_handle.scene():

                self.scene.removeItem(
                    self.rotate_handle
                )

        self.rotate_handle = None

    # -----------------------------------------------------

    def update_handles(self):

        """
        Werk de positie van alle handles bij.
        """

        item = self.selected_item()

        if item is None:

            self.hide_handles()

            return

        if not self.handles:

            self.create_handles()

        rect = item.sceneBoundingRect()

        left = rect.left()
        right = rect.right()

        top = rect.top()
        bottom = rect.bottom()

        cx = rect.center().x()
        cy = rect.center().y()

        positions = [

            (left, top),
            (cx, top),
            (right, top),

            (left, cy),
            (right, cy),

            (left, bottom),
            (cx, bottom),
            (right, bottom),

        ]

        for handle, pos in zip(
            self.handles,
            positions,
        ):

            handle.setPos(*pos)

            handle.show()

        if self.rotate_handle:

            self.rotate_handle.setPos(
                cx,
                top - 40,
            )

            self.rotate_handle.show()

        self.viewport().update()
    # =====================================================
    # Mouse Events
    # =====================================================

    def current_tool(self):

        """
        Geef de actieve tool terug.
        """

        return self.tools.current_tool()

    # -----------------------------------------------------

    def mousePressEvent(self, event):

        tool = self.current_tool()

        if tool is not None:

            tool.mouse_press(
                self,
                event,
            )

        self.update_handles()

        event.accept()

    # -----------------------------------------------------

    def mouseMoveEvent(self, event):

        tool = self.current_tool()

        if tool is not None:

            tool.mouse_move(
                self,
                event,
            )

        self.update_handles()

        event.accept()

    # -----------------------------------------------------

    def mouseReleaseEvent(self, event):

        tool = self.current_tool()

        if tool is not None:

            tool.mouse_release(
                self,
                event,
            )

        self.update_handles()

        event.accept()

    # =====================================================
    # Mouse Wheel
    # =====================================================

    def wheelEvent(self, event):

        if event.angleDelta().y() > 0:

            self.zoom_in()

        else:

            self.zoom_out()

        event.accept()
    # =====================================================
    # Zoom
    # =====================================================

    def zoom_in(self):

        """
        Zoom in.
        """

        factor = 1.15

        self.current_scale *= factor

        self.scale(
            factor,
            factor,
        )

        self.zoomChanged.emit(
            self.current_scale
        )

    # -----------------------------------------------------

    def zoom_out(self):

        """
        Zoom uit.
        """

        factor = 1 / 1.15

        self.current_scale *= factor

        self.scale(
            factor,
            factor,
        )

        self.zoomChanged.emit(
            self.current_scale
        )

    # -----------------------------------------------------

    def reset_zoom(self):

        """
        Reset zoom.
        """

        self.resetTransform()

        self.current_scale = 1.0

        self.zoomChanged.emit(
            self.current_scale
        )

    # -----------------------------------------------------

    def zoom_percentage(self):

        """
        Huidige zoom in procenten.
        """

        return int(
            self.current_scale * 100
        )

    # =====================================================
    # View
    # =====================================================

    def fit_all(self):

        """
        Toon alle items.
        """

        rect = self.scene.itemsBoundingRect()

        if rect.isNull():
            return

        self.fitInView(
            rect,
            Qt.KeepAspectRatio,
        )

        self.current_scale = 1.0

        self.zoomChanged.emit(
            self.current_scale
        )

    # -----------------------------------------------------

    def center_on_selection(self):

        """
        Centreer op selectie.
        """

        item = self.selected_item()

        if item is None:
            return

        self.centerOn(item)

    # -----------------------------------------------------

    def center_canvas(self):

        """
        Centreer op de hele scene.
        """

        self.centerOn(
            self.scene.sceneRect().center()
        )
    # =====================================================
    # Drag & Drop
    # =====================================================

    def dragEnterEvent(self, event):

        """
        Bestand wordt boven de canvas gesleept.
        """

        if event.mimeData().hasUrls():

            event.acceptProposedAction()

        else:

            event.ignore()

    # -----------------------------------------------------

    def dragMoveEvent(self, event):

        """
        Bestand beweegt over de canvas.
        """

        if event.mimeData().hasUrls():

            event.acceptProposedAction()

        else:

            event.ignore()

    # -----------------------------------------------------

    def dragLeaveEvent(self, event):

        """
        Bestand verlaat de canvas.
        """

        event.accept()

    # -----------------------------------------------------

    def dropEvent(self, event):

        """
        Verwerk één of meerdere bestanden.
        """

        urls = event.mimeData().urls()

        if not urls:

            event.ignore()

            return

        supported = (

            ".png",

            ".jpg",

            ".jpeg",

            ".bmp",

            ".dds",

        )

        loaded = 0

        for url in urls:

            filename = url.toLocalFile()

            if not filename:

                continue

            if not filename.lower().endswith(
                supported
            ):

                continue

            item = self.load_image(
                filename
            )

            if item:

                loaded += 1

        if loaded:

            self.refresh()

            event.acceptProposedAction()

        else:

            event.ignore()
    # =====================================================
    # Helpers
    # =====================================================

    def item_at(self, event):

        """
        Geef het item terug onder de muis.
        """

        return self.itemAt(
            event.position().toPoint()
        )

    # -----------------------------------------------------

    def current_tool(self):

        """
        Geef de actieve tool terug.
        """

        return self.tools.current_tool()

    # -----------------------------------------------------

    def current_layer(self):

        """
        Geef de huidige geselecteerde layer terug.
        """

        return self.selected_item()

    # -----------------------------------------------------

    def selected_position(self):

        """
        Positie van de geselecteerde layer.
        """

        item = self.selected_item()

        if item is None:

            return None

        return item.pos()

    # -----------------------------------------------------

    def template_loaded(self):

        """
        Is er een template geladen?
        """

        return self._template_item is not None

    # -----------------------------------------------------

    def canvas_size(self):

        """
        Grootte van de scene.
        """

        return self.scene.sceneRect().size()

    # -----------------------------------------------------

    def layer_count(self):

        """
        Aantal layers.
        """

        return self.layers.count()

    # -----------------------------------------------------

    def selected_count(self):

        """
        Aantal geselecteerde items.
        """

        return self.selection_manager.count()

    # -----------------------------------------------------

    def reset_view(self):

        """
        Reset camera.
        """

        self.reset_zoom()

        self.fit_all()

    # -----------------------------------------------------

    def update_canvas(self):

        """
        Volledige refresh.
        """

        self.update_handles()

        self.viewport().update()

    # -----------------------------------------------------

    def debug_info(self):

        """
        Debug informatie.
        """

        return {

            "images": self.image_count(),

            "layers": self.layer_count(),

            "selected": self.selected_count(),

            "zoom": self.zoom_percentage(),

            "template": self.template_loaded(),

        }
