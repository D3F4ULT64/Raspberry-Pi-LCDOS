"""Embedded Chromium-based web browser for the LCDOS Qt desktop."""

from pathlib import Path
from urllib.parse import quote_plus

from PySide6.QtCore import QStandardPaths, QUrl, Qt
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QToolButton,
    QVBoxLayout,
    QWidget,
)


def url_for_input(text: str) -> QUrl:
    """Turn an address-bar entry into an HTTP(S) URL or a Google search."""
    value = text.strip()
    if not value:
        return QUrl("about:blank")

    # Plain words and phrases are searches; dotted names are treated as hosts.
    if any(character.isspace() for character in value) or (
        "." not in value
        and "://" not in value
        and not value.lower().startswith(("localhost", "127.0.0.1", "[::1]"))
    ):
        return QUrl("https://www.google.com/search?q=" + quote_plus(value))

    if "://" not in value:
        scheme = "http" if value.lower().startswith(
            ("localhost", "127.0.0.1", "[::1]")
        ) else "https"
        value = scheme + "://" + value

    url = QUrl(value)
    if not url.isValid() or not url.host() or url.scheme().lower() not in {"http", "https"}:
        return QUrl("https://www.google.com/search?q=" + quote_plus(text.strip()))
    return url


class BrowserWindow(QWidget):
    """A small browser window rendered inside the LCDOS workspace."""

    HOME_URL = QUrl("https://www.google.com")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Web Browser")
        self.setMinimumSize(420, 300)

        toolbar = QHBoxLayout()
        toolbar.setContentsMargins(0, 0, 0, 0)
        toolbar.setSpacing(6)

        self.back_button = self._tool_button("←", "Go back", self._go_back)
        self.forward_button = self._tool_button("→", "Go forward", self._go_forward)
        self.reload_button = self._tool_button("⟳", "Reload page", self._reload)
        self.home_button = self._tool_button("⌂", "Open home page", self._go_home)

        self.address_bar = QLineEdit()
        self.address_bar.setClearButtonEnabled(True)
        self.address_bar.setPlaceholderText("Search Google or enter a web address")
        self.address_bar.setAccessibleName("Web address")
        self.address_bar.returnPressed.connect(self.navigate)

        self.go_button = self._tool_button("Go", "Open the address", self.navigate)

        for widget in (
            self.back_button,
            self.forward_button,
            self.reload_button,
            self.home_button,
        ):
            toolbar.addWidget(widget)
        toolbar.addWidget(self.address_bar, 1)
        toolbar.addWidget(self.go_button)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(4)
        self.progress.setMaximumHeight(4)
        self.progress.hide()

        self.view = QWebEngineView(self)
        self.view.setObjectName("LCDOSBrowserView")

        # Keep browser cookies and cache between LCDOS sessions.
        app_data = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppDataLocation
        )
        data_dir = Path(app_data or (Path.home() / ".local/share/lcdos")) / "browser"
        storage_dir = data_dir / "storage"
        cache_dir = data_dir / "cache"
        storage_dir.mkdir(parents=True, exist_ok=True)
        cache_dir.mkdir(parents=True, exist_ok=True)

        self.profile = QWebEngineProfile("LCDOSBrowser", self)
        self.profile.setPersistentStoragePath(str(storage_dir))
        self.profile.setCachePath(str(cache_dir))
        self.profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies
        )
        page = QWebEnginePage(self.profile, self.view)
        self.view.setPage(page)

        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("BrowserStatus")
        self.status_label.setStyleSheet("color: #aab6ca; padding: 3px 2px;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 6)
        layout.setSpacing(5)
        layout.addLayout(toolbar)
        layout.addWidget(self.progress)
        layout.addWidget(self.view, 1)
        layout.addWidget(self.status_label)

        self.view.urlChanged.connect(self._update_address)
        self.view.titleChanged.connect(self._update_title)
        self.view.loadProgress.connect(self._update_progress)
        self.view.loadFinished.connect(self._load_finished)

        self.view.setUrl(self.HOME_URL)

    @staticmethod
    def _tool_button(label, tooltip, callback):
        button = QToolButton()
        button.setText(label)
        button.setToolTip(tooltip)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(callback)
        return button

    def navigate(self):
        url = url_for_input(self.address_bar.text())
        if url.isValid():
            self.view.setUrl(url)
            self.address_bar.clearFocus()

    def _go_back(self):
        self.view.back()

    def _go_forward(self):
        self.view.forward()

    def _reload(self):
        self.view.reload()

    def _go_home(self):
        self.view.setUrl(self.HOME_URL)

    def _update_address(self, url):
        self.address_bar.setText(url.toDisplayString())

    def _update_title(self, title):
        self.setWindowTitle((title or "Web Browser") + " — LCDOS Browser")

    def _update_progress(self, value):
        self.progress.setValue(value)
        self.progress.setVisible(value < 100)
        self.status_label.setText("Loading… " + str(value) + "%")

    def _load_finished(self, success):
        self.progress.hide()
        self.status_label.setText("Page loaded" if success else "This page could not be loaded")
