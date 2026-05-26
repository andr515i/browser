import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QTabWidget, QGraphicsBlurEffect
from PyQt6.QtCore import Qt, QUrl, QEvent
from PyQt6.QtWebEngineWidgets import QWebEngineView
from searchBar import SearchBar
from overlay import Overlay


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()

        # Set the main window title and dimensions
        self.setWindowTitle("Simple Browser")
        self.setGeometry(0, 0, 1920, 1080)

        # Initialize the tab widget for managing browser tabs
        self.tab_widget = QTabWidget()

        # Allow tabs to be closable
        self.tab_widget.setTabsClosable(True)

        # Connect signals for tab close and tab change events
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        self.tab_widget.currentChanged.connect(self.current_tab_changed)

        # Set the tab widget as the central widget of the main window
        self.setCentralWidget(self.tab_widget)

        # Initialize the overlay and search bar components
        self.overlay = Overlay(self)
        self.overlay.hide()  # Hide overlay initially
        self.search_bar = SearchBar(self.overlay, main_window=self)
        self.search_bar.hide()  # Hide search bar initially

        # Open the first tab
        self.open_tab()

    def open_tab(self, qurl=None, label="New Tab"):
        # Open a new tab with the specified URL or default to Google
        if qurl is None:
            qurl = QUrl("http://www.google.com")

        # Create a new browser view and set its URL
        browser = QWebEngineView()
        browser.setUrl(qurl)

        # Add the browser view as a new tab and set it as the current tab
        i = self.tab_widget.addTab(browser, label)
        self.tab_widget.setCurrentIndex(i)

        # Update the tab title when the browser's title changes
        browser.titleChanged.connect(self.update_tab_title)

    def current_tab_changed(self, index):
        # Handle tab change events (currently unused)
        browser = self.tab_widget.widget(index)
        if browser:
            url = browser.url()  # Assigned but not used

    def close_tab(self, index):
        # Prevent closing the last remaining tab
        if self.tab_widget.count() < 2:
            return

        # Remove the tab at the specified index
        self.tab_widget.removeTab(index)

    def current_browser(self):
        # Get the currently active browser view
        return self.tab_widget.currentWidget()

    def navigate_to_url(self):
        # Navigate to the URL entered in the search bar
        url = self.url_bar.text()
        if "." in url:
            if not url.startswith(("http://", "https://")):
                url = "http://" + url
        else:
            url = "https://www.google.com/search?q=" + url

        # Set the URL in the current browser view
        self.current_browser().setUrl(QUrl(url))

    def update_tab_title(self, title):
        # Update the tab title when the browser's title changes
        browser = self.sender()
        index = self.tab_widget.indexOf(browser)
        if index != -1:
            self.tab_widget.setTabText(index, title)

    def keyPressEvent(self, event):
        # Handle keyboard shortcuts for various actions
        key = event.key()
        modifiers = event.modifiers()

        if modifiers == Qt.KeyboardModifier.ControlModifier:
            # Handle Ctrl-based shortcuts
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
            # Handle Alt-based shortcuts for switching tabs
            index = key - Qt.Key.Key_1
            if 0 <= index < self.tab_widget.count():
                self.tab_widget.setCurrentIndex(index)
        else:
            # Handle other shortcuts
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
                    # Hide search bar and overlay, and remove blur effect
                    self.search_bar.hide()
                    self.overlay.hide()
                    self.current_browser().setGraphicsEffect(None)

    def eventFilter(self, source, event):
        # Intercept keypress events and delegate to keyPressEvent
        if event.type() == QEvent.Type.KeyPress:
            return self.keyPressEvent(event) or super().eventFilter(source, event)
        return super().eventFilter(source, event)

    def scroll_down(self, amount):
        # Scroll down the current browser view by the specified amount
        amountToScroll = 100 * amount
        self.current_browser().page().runJavaScript(
            f"window.scrollBy(0,{amountToScroll});")

    def scroll_up(self, amount):
        # Scroll up the current browser view by the specified amount
        amountToScroll = -100 * amount
        self.current_browser().page().runJavaScript(
            f"window.scrollBy(0,{amountToScroll});")

    def search_bar_ui_hide(self):
        # Hide the search bar and overlay, and remove blur effect
        self.search_bar.hide()
        self.overlay.hide()
        self.current_browser().setGraphicsEffect(None)

    def search_bar_ui_show(self):
        # Show the search bar and overlay, and apply a blur effect
        self.overlay.resize(self.size())
        self.overlay.show()
        self.search_bar.resize(200, 50)
        self.search_bar.move(int(self.width() / 2 - 100),
                             int(self.height() / 2 - 25))
        self.search_bar.input.clear()
        self.search_bar.input.setFocus()
        self.search_bar.show()

        # Apply a blur effect to the current browser view
        blur_effect = QGraphicsBlurEffect()
        blur_effect.setBlurRadius(5)
        self.current_browser().setGraphicsEffect(blur_effect)

    def search_bar_ui(self):
        # Toggle the visibility of the search bar
        if self.search_bar.isVisible():
            self.search_bar.hide()
        else:
            self.search_bar_ui_show()

    def resizeEvent(self, event):
        # Adjust overlay and search bar positions on window resize
        self.overlay.resize(self.size())
        self.search_bar.move(int(self.width() / 2 - 100),
                             int(self.height() / 2 - 25))
        super().resizeEvent(event)

    def close_event(self, event):
        # Clean up browser widgets on application close
        for index in range(self.tab_widget.count()):
            browser = self.tab_widget.widget(index)
            if browser:
                browser.deleteLater()
        event.accept()


if __name__ == "__main__":
    # Entry point for the application
    app = QApplication(sys.argv)
    window = Browser()
    window.show()
    sys.exit(app.exec())
