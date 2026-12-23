"""A small native Qt text editor."""

from pathlib import Path

from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)


class NotepadWindow(QWidget):
    def __init__(self, file_path: str | None = None, parent=None):
        super().__init__(parent)
        self.path = Path(file_path).expanduser() if file_path else None
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("Start typing…")
        self.editor.textChanged.connect(self._update_title)

        self.path_label = QLabel()
        self.path_label.setStyleSheet("color: #aab6ca;")
        open_button = QPushButton("Open")
        save_button = QPushButton("Save")
        save_as_button = QPushButton("Save as…")
        save_button.setObjectName("AccentButton")

        open_button.clicked.connect(self.open_file)
        save_button.clicked.connect(self.save_file)
        save_as_button.clicked.connect(self.save_file_as)

        actions = QHBoxLayout()
        actions.addWidget(self.path_label, 1)
        actions.addWidget(open_button)
        actions.addWidget(save_as_button)
        actions.addWidget(save_button)

        layout = QVBoxLayout(self)
        layout.addLayout(actions)
        layout.addWidget(self.editor, 1)

        if self.path and self.path.is_file():
            self.editor.setPlainText(self.path.read_text(encoding="utf-8", errors="replace"))
        self._update_title()

    def _update_title(self):
        name = self.path.name if self.path else "Untitled"
        dirty = " •" if self.editor.document().isModified() else ""
        self.path_label.setText(f"{name}{dirty}")

    def open_file(self):
        name, _ = QFileDialog.getOpenFileName(
            self, "Open text file", str(Path.home()), "Text files (*)"
        )
        if not name:
            return
        try:
            self.path = Path(name)
            self.editor.setPlainText(
                self.path.read_text(encoding="utf-8", errors="replace")
            )
            self.editor.document().setModified(False)
            self._update_title()
        except OSError as error:
            QMessageBox.warning(self, "Could not open file", str(error))

    def save_file(self):
        if self.path is None:
            return self.save_file_as()
        try:
            self.path.write_text(self.editor.toPlainText(), encoding="utf-8")
            self.editor.document().setModified(False)
            self._update_title()
            return True
        except OSError as error:
            QMessageBox.warning(self, "Could not save file", str(error))
            return False

    def save_file_as(self):
        name, _ = QFileDialog.getSaveFileName(
            self, "Save text file", str(Path.home() / "Untitled.txt"), "Text files (*)"
        )
        if not name:
            return False
        self.path = Path(name)
        return self.save_file()
