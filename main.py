import sys
from PySide6.QtWidgets import QApplication
from ui.mainwindow import MainWindow
from app.version import APP_VERSION, PRODUCT_NAME
from branding.manager import BrandManager
from PySide6.QtWidgets import QSplashScreen


def main():
    app = QApplication(sys.argv)

    app.setApplicationName(PRODUCT_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("Yolo Inc")

    brand = BrandManager()
    splash_pixmap = brand.splash()
    splash = QSplashScreen(splash_pixmap) if not splash_pixmap.isNull() else None
    if splash:
        splash.showMessage(brand.version + " | Build " + brand.build)
        splash.show()
        app.processEvents()
    window = MainWindow()
    window.show()
    if splash:
        splash.finish(window)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
