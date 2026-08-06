import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from ui.mainwindow import MainWindow
from app.version import APP_VERSION, PRODUCT_NAME
from branding.manager import BrandManager
from PySide6.QtWidgets import QSplashScreen
from PySide6.QtCore import QTimer
from ui.gameconnection import GameConnectionWizard
from app.developer_diagnostics import initialize_debug_logging


def main():
    if "--version" in sys.argv:
        from app.version import VERSION_INFO
        sys.stdout.write(VERSION_INFO.display + "\n")
        return 0
    debug = initialize_debug_logging(Path(__file__).resolve().parent)
    app = QApplication(sys.argv)
    debug.install(app)

    app.setApplicationName(PRODUCT_NAME)
    app.setApplicationVersion(BrandManager().release_version)
    app.setOrganizationName("Yolo Inc")

    brand = BrandManager()
    splash_pixmap = brand.splash()
    splash = QSplashScreen(splash_pixmap) if not splash_pixmap.isNull() else None
    if splash:
        splash.showMessage(brand.release_version + " | Build " + brand.build)
        splash.show()
        app.processEvents()
    window = MainWindow()
    debug.attach(window.context, window)
    window.show()
    if splash:
        splash.finish(window)
    linked = [window.context.game_connections.linked(game) for game in ("ETS2", "ATS")]
    if not any(connection and connection.valid for connection in linked):
        QTimer.singleShot(0, lambda: GameConnectionWizard(window.context, window).exec())

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
