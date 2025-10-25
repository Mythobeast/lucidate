from PySide6.QtGui import QPalette, QColor
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel

BG_PAUSED = QColor('lightGray')
BG_ACTIVE = QColor('white')

class FolderWidget(QWidget):
    def __init__(self, parent=None, foldername=None):
        super().__init__(parent)
        self.foldername = foldername

        self.setMaximumHeight(40)

        self.layout = QHBoxLayout()
        self.setLayout(self.layout)
        self.namebox = QLabel(self.foldername)
        self.namebox.setAutoFillBackground(True)
        self.layout.addWidget(self.namebox)
        self.mailcount = QLabel("??? messages")
        self.mailcount.setAutoFillBackground(True)
        self.layout.addWidget(self.mailcount)
        self.rulecount = QLabel("??? rules")
        self.rulecount.setAutoFillBackground(True)
        self.layout.addWidget(self.rulecount)

    def set_message_count(self, mailcount):
        self.mailcount.setText(str(mailcount))

    def set_rule_count(self, rulecount):
        self.rulecount.setText(str(rulecount))


exprestoll = "fpCEsNYLOvh^1GyAvo"