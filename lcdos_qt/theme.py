"""Visual theme for the LCDOS Qt desktop."""

from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import QApplication

BACKGROUND = "#111827"
PANEL = "#182235"
PANEL_ALT = "#202d43"
TEXT = "#f4f6fb"
MUTED = "#aab6ca"
ACCENT = "#8b7cff"
ACCENT_HOVER = "#a99dff"
BORDER = "#34435d"


def apply_theme(app: QApplication) -> None:
    app.setFont(QFont("Ubuntu", 10))
    app.setStyleSheet(
        """
        QWidget {
            color: #f4f6fb;
            font-family: "Ubuntu", "Noto Sans", sans-serif;
            font-size: 10pt;
        }
        QMainWindow, QDialog {
            background: #111827;
        }
        QFrame#TopPanel {
            background: rgba(17, 24, 39, 242);
            border-bottom: 1px solid #34435d;
        }
        QFrame#DockPanel {
            background: rgba(17, 24, 39, 238);
            border: 1px solid #46536c;
            border-radius: 17px;
        }
        QPushButton, QToolButton {
            background: #202d43;
            border: 1px solid #34435d;
            border-radius: 9px;
            padding: 7px 12px;
        }
        QPushButton:hover, QToolButton:hover {
            background: #303e58;
            border-color: #8b7cff;
        }
        QPushButton:pressed, QToolButton:pressed {
            background: #4b438c;
        }
        QPushButton#AccentButton {
            background: #7567df;
            border-color: #8b7cff;
            color: white;
            font-weight: 600;
        }
        QPushButton#AccentButton:hover {
            background: #887cf0;
        }
        QLineEdit, QPlainTextEdit, QTextEdit, QTreeView, QListWidget {
            background: #101827;
            color: #f4f6fb;
            border: 1px solid #34435d;
            border-radius: 8px;
            padding: 7px;
            selection-background-color: #6558c7;
        }
        QHeaderView::section {
            background: #202d43;
            color: #dce3ef;
            border: 0;
            padding: 6px;
        }
        QMenu {
            background: #202d43;
            border: 1px solid #46536c;
            padding: 5px;
        }
        QMenu::item {
            padding: 7px 24px 7px 12px;
            border-radius: 5px;
        }
        QMenu::item:selected {
            background: #4b438c;
        }
        QScrollBar:vertical {
            background: #151f30;
            width: 11px;
            margin: 2px;
        }
        QScrollBar::handle:vertical {
            background: #46536c;
            min-height: 25px;
            border-radius: 5px;
        }
        QScrollBar:horizontal {
            background: #151f30;
            height: 11px;
            margin: 2px;
        }
        QScrollBar::handle:horizontal {
            background: #46536c;
            min-width: 25px;
            border-radius: 5px;
        }
        QMdiArea {
            border: none;
            background: qlineargradient(
                x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #17233a, stop: 0.55 #29314f, stop: 1 #46395f
            );
        }
        QMdiSubWindow {
            background: #182235;
            border: 1px solid #53627d;
            border-radius: 9px;
        }
        QStatusBar {
            background: #182235;
            color: #aab6ca;
        }
        """
    )
