"""RetroHub Desktop - point d'entrée."""
import sys

from PySide6.QtWidgets import QApplication

from interface import MainWindow

VERSION = "0.1.0"


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("RetroHub")
    window = MainWindow(VERSION)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
