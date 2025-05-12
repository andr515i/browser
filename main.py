import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QTabWidget, QToolBar, QGraphicsBlurEffect
from PyQt6.QtCore import Qt, QUrl, QEvent
from PyQt6.QtWebEngineWidgets import QWebEngineView
from searchBar import SearchBar
from overlay import Overlay


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Web Browser")
        self.setGeometry(0, 0, 1920, 1080)

        self.tab_widget = QTabWidget()

        self.tab_widget.setTabsClosable(True)

        self.tab_widget.tabCloseRequested.connect(self.close_tab)

        self.tab_widget.currentChanged.connect(self.current_tab_changed)

        self.setCentralWidget(self.tab_widget)

        self.overlay = Overlay(self)

        self.overlay.hide()

        self.search_bar = SearchBar(self.overlay, main_window=self)

        self.search_bar.hide()

        self.open_tab()

    def open_tab(self, qurl=None, label="New Tab"):
        if qurl is None:
            qurl = QUrl("http://www.google.com")

        browser = QWebEngineView()
        browser.setUrl(qurl)
        i = self.tab_widget.addTab(browser, label)
        self.tab_widget.setCurrentIndex(i)
        browser.titleChanged.connect(self.update_tab_title)

    def current_tab_changed(self, index):
        browser = self.tab_widget.widget(index)
        if browser:
            url = browser.url()

    def close_tab(self, index):
        if self.tab_widget.count() < 2:
            return

        self.tab_widget.removeTab(index)

    def current_browser(self):
        return self.tab_widget.currentWidget()

    def navigate_to_url(self):
        url = self.url_bar.text()
        if "." in url:
            if not url.startswith(("http://", "https://")):
                url = "http://" + url
        else:
            url = "https://www.google.com/search?q=" + url

        self.current_browser().setUrl(QUrl(url))

    def update_tab_title(self, title):
        browser = self.sender()
        index = self.tab_widget.indexOf(browser)

        if index != -1:
            self.tab_widget.setTabText(index, title)

    def keyPressEvent(self, event):
        key = event.key()
        modifiers = event.modifiers()

        if modifiers == Qt.KeyboardModifier.ControlModifier:
            match key:
                case Qt.Key.Key_D:
                    self.scroll_down(3)
                case Qt.Key.Key_U:
                    self.scroll_up(3)
                case Qt.Key.Key_L:
                    self.search_bar_ui()
                case Qt.Key.Key_W:
                    self.close_tab(self.tab_widget.currentIndex())
                case Qt.Key.Key_T:
                    self.open_tab()
                case Qt.Key.Key_Q:
                    self.close()
        elif modifiers == Qt.KeyboardModifier.AltModifier:
            index = key - Qt.Key.Key_1
            if 0 <= index < self.tab_widget.count():
                self.tab_widget.setCurrentIndex(index)
        else:
            match key:
                case Qt.Key.Key_J:
                    self.scroll_down(1)
                case Qt.Key.Key_K:
                    self.scroll_up(1)
                case Qt.Key.Key_H:
                    self.tab_widget.setCurrentIndex(
                        max(0, self.tab_widget.currentIndex() - 1))
                case Qt.Key.Key_L:
                    self.tab_widget.setCurrentIndex(
                        min(self.tab_widget.currentIndex() + 1, self.tab_widget.count() - 1))
                case Qt.Key.Key_Comma:
                    self.current_browser().back()
                case Qt.Key.Key_Period:
                    self.current_browser().forward()
                case Qt.Key.Key_Escape:
                    self.search_bar.hide()
                    self.overlay.hide()
                    self.current_browser().setGraphicsEffect(None)

    def eventFilter(self, source, event):
        if event.type() == QEvent.Type.KeyPress:
            return self.keyPressEvent(event) or super().eventFilter(source, event)
        return super().eventFilter(source, event)

    def scroll_down(self, amount):
        amountToScroll = 100 * amount
        self.current_browser().page().runJavaScript(
            f"window.scrollBy(0,{amountToScroll});")

    def scroll_up(self, amount):
        amountToScroll = -100 * amount
        self.current_browser().page().runJavaScript(
            f"window.scrollBy(0,{amountToScroll});")

    def search_bar_ui_hide(self):
        self.search_bar.hide()
        self.overlay.hide()
        self.current_browser().setGraphicsEffect(None)

    def search_bar_ui_show(self):
        self.overlay.resize(self.size())
        self.overlay.show()
        self.search_bar.resize(200, 50)
        self.search_bar.move(int(self.width() / 2 - 100),
                             int(self.height() / 2 - 25))
        self.search_bar.input.clear()
        self.search_bar.input.setFocus()
        self.search_bar.show()

        # blur effect
        blur_effect = QGraphicsBlurEffect()
        blur_effect.setBlurRadius(5)
        self.current_browser().setGraphicsEffect(blur_effect)

    def search_bar_ui(self):
        if self.search_bar.isVisible():
            self.search_bar.hide()
        else:
            self.search_bar_ui_show()

    def resizeEvent(self, event):
        self.overlay.resize(self.size())
        self.search_bar.move(int(self.width() / 2 - 100),
                             int(self.height() / 2 - 25))
        super().resizeEvent(event)

    def close_event(self, event):
        for index in range(self.tab_widget.count()):
            browser = self.tab_widget.widget(index)
            if browser:
                browser.deleteLater()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Browser()
    window.show()
    sys.exit(app.exec())
