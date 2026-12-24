"""A home-folder file manager using Qt's filesystem model."""

from pathlib import Path

from PySide6.QtCore import QDir, QModelIndex, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QFileSystemModel,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTreeView,
    QVBoxLayout,
    QWidget,
)


class FileManagerWindow(QWidget):
    def __init__(self, open_text_file=None, parent=None):
        super().__init__(parent)
        self.open_text_file = open_text_file
        self.model = QFileSystemModel(self)
        self.model.setFilter(QDir.Filter.AllEntries | QDir.Filter.NoDotAndDotDot)
        self.model.setRootPath(str(Path.home()))

        self.tree = QTreeView()
        self.tree.setModel(self.model)
        self.tree.setRootIndex(self.model.index(str(Path.home())))
        self.tree.setSortingEnabled(True)
        self.tree.doubleClicked.connect(self.open_item)
        self.tree.setColumnWidth(0, 280)

        self.location = QLabel(str(Path.home()))
        self.location.setStyleSheet("color: #aab6ca;")
        home_button = QPushButton("Home")
        home_button.clicked.connect(self.go_home)

        header = QHBoxLayout()
        header.addWidget(self.location, 1)
        header.addWidget(home_button)

        layout = QVBoxLayout(self)
        layout.addLayout(header)
        layout.addWidget(self.tree, 1)

    def go_home(self):
        index = self.model.index(str(Path.home()))
        self.tree.setRootIndex(index)
        self.location.setText(str(Path.home()))

    def open_item(self, index: QModelIndex):
        path = Path(self.model.filePath(index))
        if path.is_dir():
            self.tree.setRootIndex(index)
            self.location.setText(str(path))
            return
        if path.suffix.lower() in {".txt", ".md", ".py", ".json", ".log", ".ini", ".cfg"} and self.open_text_file:
            try:
                self.open_text_file(str(path))
            except OSError as error:
                QMessageBox.warning(self, "Could not open file", str(error))
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))
