from PyQt6.QtWidgets import QWidget


class Overlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()

    def initUI(self):
        self.resize(self.parent().size())
        self.setStyleSheet("background-color: rgba(0, 0, 0, 128);")
