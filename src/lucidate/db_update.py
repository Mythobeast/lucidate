from PySide6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget
from PySide6.QtCore import QThread, QObject, Signal, Slot
import time




if __name__ == "__main__":
    from PySide6.QtCore import QTimer

    app = QApplication([])
    window = MainWindow()
    window.show()
    app.exec()
