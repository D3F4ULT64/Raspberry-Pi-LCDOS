"""Searchable application launcher."""

from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
)


APP_ENTRIES = [
    ("Files", "files", "Home folder and documents"),
    ("Terminal", "terminal", "Run Ubuntu shell commands"),
    ("Text Editor", "notepad", "Create and edit text files"),
    ("Calculator", "calculator", "Basic arithmetic"),
    ("System Information", "system", "About this Linux computer"),
    ("Web Browser", "browser", "Open the host system browser"),
]


class LauncherDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Applications")
        self.setModal(True)
        self.setMinimumSize(430, 470)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.selected_app = None

        title = QLabel("Applications")
        title.setStyleSheet("font-size: 20pt; font-weight: 700;")
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search applications…")
        self.list = QListWidget()

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(self.search)
        layout.addWidget(self.list, 1)

        self.search.textChanged.connect(self.filter_items)
        self.list.itemActivated.connect(self._activate)
        self.list.itemDoubleClicked.connect(self._activate)
        self._populate()

    def _populate(self):
        self.list.clear()
        for title, app_id, description in APP_ENTRIES:
            item = QListWidgetItem(f"{title}\n{description}")
            item.setData(Qt.ItemDataRole.UserRole, app_id)
            item.setSizeHint(QSize(380, 58))
            self.list.addItem(item)
        self.filter_items(self.search.text())

    def filter_items(self, text):
        needle = text.casefold().strip()
        for index in range(self.list.count()):
            item = self.list.item(index)
            item.setHidden(needle not in item.text().casefold())

    def _activate(self, item):
        app_id = item.data(Qt.ItemDataRole.UserRole)
        if app_id:
            self.selected_app = app_id
            self.accept()
