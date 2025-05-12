import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *


class SearchBar(QWidget):
    def __init__(self, parent=None, main_window=None):
        super().__init__(parent)
        self.initUI()
        self.main_window = main_window

    def initUI(self):
        self.resize(200, 50),
        self.setStyleSheet("background-color: rgba(255, 255, 255, 0.9);")
        self.input = QLineEdit(self)
        self.input.setGeometry(10, 10, 180, 30)
        self.input.returnPressed.connect(self.onReturnPressed)

    def onReturnPressed(self):
        query = self.input.text()
        if "." in query or query.startswith(("http://", "https://")):
            if not query.startswith(("http://", "https://")):
                query = "http://" + query
            self.main_window.current_browser().setUrl(QUrl(query))
        else:
            # Perform a Google search
            self.main_window.current_browser().setUrl(
                QUrl(f"https://www.google.com/search?q={query}"))
        self.hide()
        self.main_window.overlay.hide()
        self.main_window.current_browser().setGraphicsEffect(None)
