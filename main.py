import sys
from PySide6.QtWidgets import QApplication
from ui.mainwindow import MainWindow


def main():
    app = QApplication(sys.argv)

    app.setApplicationName("ETS2 AI Skin Studio")
    app.setOrganizationName("Yolo Inc")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
