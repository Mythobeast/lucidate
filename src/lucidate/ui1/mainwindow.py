from PySide6.QtCore import QSize, QTimer, QThread, QObject, Signal, Slot
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QPushButton, QStatusBar, QScrollArea,
)

from lucidate.engine.dbobs.mailfolder import MailFolder
from lucidate.ui1.folderwidget import FolderWidget


class Initializer(QObject):
    progress = Signal(str)
    finished = Signal()
    def __init__(self, parent=None):
        super(Initializer, self).__init__(parent)
        self.context = None

    def run(self):
        # Example long initialization
        self.context.initialize()
        self.context.load_folders(self)

        self.finished.emit()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.context = None
        self.setWindowTitle("Lucidate your mailbox")
        self.setMinimumSize(QSize(400, 300))

        self.scrollArea = QScrollArea()
        self.scrollArea.setWidgetResizable(True)
        self.setCentralWidget(self.scrollArea)

        self.primewidget = QWidget(self)
        self.scrollArea.setWidget(self.primewidget)
        self.layout = QVBoxLayout()
        self.primewidget.setLayout(self.layout)

        self.statusbar = QStatusBar(self)
        self.setStatusBar(self.statusbar)

#        self.button = QPushButton("Press Me!")
#        self.layout.addWidget(self.button)
#        self.button.released.connect(self.button_was_released)

    def button_was_released(self):
        self.add_folder("somename")

    def add_folder(self, foldername):
        print(f"Adding folder {foldername}")
        thisfolder = FolderWidget(self, foldername)
        self.layout.addWidget(thisfolder)
        return thisfolder

    def initialize(self):
        print(f"Initializing main window")
        self.context.initialize()
        self.load_folders()
#        QTimer.singleShot(0, self.context.scan_folders)

        print(f"Finished initializing main window")

    def load_folders(self):

        folders = MailFolder().select_objects(self.context.dbmgr)

        for folder in folders:
            print(f"Loading folder {folder.v['fqn']}")
            folderob = MailFolder.create_folder(self.context, folder.v)
            self.context.folders[folderob.v_fqn] = folderob
            if len(folderob.rules) > 0:
                self.layout.addWidget(folderob.widget)
            self.layout.update()


    @Slot(str)
    def update_status(self, message):
        self.statusbar.showMessage(message)

    @Slot()
    def init_done(self):
        self.statusbar.showMessage("Initialization complete!")



class MainWindow2(QMainWindow):
    def __init__(self):
        super().__init__()
        self.context = None
        self.setWindowTitle("Something")
        self.setMinimumSize(QSize(800, 600))

        self.scrollArea = QScrollArea()
        self.scrollArea.setWidgetResizable(True)
        self.setCentralWidget(self.scrollArea)

        self.primewidget = QWidget(self)
        self.scrollArea.setWidget(self.primewidget)
        self.layout = QVBoxLayout()
        self.primewidget.setLayout(self.layout)

        self.button = QPushButton("Press Me!")
        self.layout.addWidget(self.button)
        self.button.released.connect(self.button_was_released)

    def button_was_released(self):
        self.add_folder("somename")

    def add_folder(self, foldername):
        print(f"Adding folder {foldername}")
        thisfolder = FolderWidget(self, foldername)
        self.layout.addWidget(thisfolder)
        return thisfolder

    def initialize(self):
        print(f"Initializing main window")
        self.context.initialize()
        self.load_folders()
#        QTimer.singleShot(0, self.context.scan_folders)

        print(f"Finished initializing main window")

    def load_folders(self):

        folders = MailFolder().select_objects(self.context.dbmgr)

        for folder in folders:
            print(f"Loading folder {folder.v['fqn']}")
            folderob = MailFolder.create_folder(self.context, folder.v)
            self.context.folders[folderob.v_fqn] = folderob
            if len(folderob.rules) > 0:
                self.layout.addWidget(folderob.widget)
            self.layout.update()


    @Slot(str)
    def update_status(self, message):
        self.statusbar.showMessage(message)

    @Slot()
    def init_done(self):
        self.statusbar.showMessage("Initialization complete!")


