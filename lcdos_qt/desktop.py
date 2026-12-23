"""Full-screen Qt desktop shell with an internal window manager."""

import platform
from datetime import datetime

from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QAction, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMdiArea,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from .apps.browser import BrowserWindow
from .apps.calculator import CalculatorWindow
from .apps.files import FileManagerWindow
from .apps.notepad import NotepadWindow
from .apps.system import SystemInfoWindow
from .apps.terminal import TerminalWindow
from .launcher import LauncherDialog


class LCDOSDesktop(QMainWindow):
    """LCDOS shell; Ubuntu remains the host operating system."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("LCDOS")
        self.setMinimumSize(800, 500)
        self._build_shell()
        self._install_shortcuts()
        self._clock_timer = QTimer(self)
        self._clock_timer.timeout.connect(self._update_clock)
        self._clock_timer.start(1000)
        self._update_clock()

    def _build_shell(self):
        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        top = QFrame()
        top.setObjectName("TopPanel")
        top.setFixedHeight(42)
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(18, 3, 16, 3)

        brand = QLabel("◈  LCDOS")
        brand.setStyleSheet("font-size: 12pt; font-weight: 700; color: #c8c0ff;")
        self.apps_button = QPushButton("Activities")
        self.apps_button.clicked.connect(self.show_launcher)
        self.clock_label = QLabel()
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.host_label = QLabel(platform.node() or "Ubuntu host")
        self.host_label.setStyleSheet("color: #aab6ca;")
        power_button = QToolButton()
        power_button.setText("⏻")
        power_button.setToolTip("Session options")
        power_button.clicked.connect(self.show_session_menu)

        top_layout.addWidget(brand)
        top_layout.addWidget(self.apps_button)
        top_layout.addStretch(1)
        top_layout.addWidget(self.clock_label)
        top_layout.addStretch(1)
        top_layout.addWidget(self.host_label)
        top_layout.addWidget(power_button)

        self.workspace = QMdiArea()
        self.workspace.setViewMode(QMdiArea.ViewMode.SubWindowView)
        self.workspace.setActivationOrder(QMdiArea.WindowOrder.ActivationHistoryOrder)
        self.workspace.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.workspace.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.workspace.setBackground(
            self.workspace.palette().brush(self.workspace.palette().ColorRole.Dark)
        )
        self.workspace.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.workspace.customContextMenuRequested.connect(self.show_desktop_menu)
        self.workspace.setToolTip("Right-click for desktop actions")

        self.desktop_icons = []
        for symbol, label, app_id in [
            ("▤", "Files", "files"),
            ("›_", "Terminal", "terminal"),
            ("✎", "Text Editor", "notepad"),
            ("＋", "Calculator", "calculator"),
            ("ⓘ", "System Info", "system"),
            ("◎", "Web Browser", "browser"),
        ]:
            icon_button = QToolButton(self.workspace.viewport())
            icon_button.setText(f"{symbol}\n{label}")
            icon_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextOnly)
            icon_button.setAutoRaise(True)
            icon_button.setFixedSize(86, 72)
            icon_button.setToolTip(f"Open {label}")
            icon_button.setStyleSheet(
                "QToolButton { background: transparent; border: 1px solid transparent; "
                "border-radius: 10px; padding: 5px; font-size: 10pt; }"
                "QToolButton:hover { background: rgba(255,255,255,35); "
                "border: 1px solid rgba(255,255,255,70); }"
            )
            icon_button.clicked.connect(
                lambda checked=False, key=app_id: self.open_app(key)
            )
            self.desktop_icons.append(icon_button)
        QTimer.singleShot(0, self._position_desktop_icons)

        dock = QFrame()
        dock.setObjectName("DockPanel")
        dock.setFixedHeight(76)
        dock_layout = QHBoxLayout(dock)
        dock_layout.setContentsMargins(12, 8, 12, 8)
        dock_layout.setSpacing(8)
        dock_layout.addStretch(1)
        for symbol, label, app_id in [
            ("◫", "Files", "files"),
            ("›_", "Terminal", "terminal"),
            ("✎", "Editor", "notepad"),
            ("＋", "Calculator", "calculator"),
            ("ⓘ", "System", "system"),
            ("◎", "Web", "browser"),
        ]:
            button = QToolButton()
            button.setText(f"{symbol}\n{label}")
            button.setMinimumSize(72, 56)
            button.setToolTip(label)
            button.clicked.connect(lambda checked=False, key=app_id: self.open_app(key))
            dock_layout.addWidget(button)
        dock_layout.addStretch(1)

        dock_holder = QWidget()
        dock_holder_layout = QHBoxLayout(dock_holder)
        dock_holder_layout.setContentsMargins(0, 8, 0, 8)
        dock_holder_layout.addStretch(1)
        dock_holder_layout.addWidget(dock)
        dock_holder_layout.addStretch(1)

        root_layout.addWidget(top)
        root_layout.addWidget(self.workspace, 1)
        root_layout.addWidget(dock_holder)
        self.setCentralWidget(root)

    def _install_shortcuts(self):
        quit_shortcut = QShortcut(QKeySequence("Ctrl+Alt+Q"), self)
        quit_shortcut.activated.connect(self.close)
        launcher_shortcut = QShortcut(QKeySequence("Ctrl+Space"), self)
        launcher_shortcut.activated.connect(self.show_launcher)
        terminal_shortcut = QShortcut(QKeySequence("Ctrl+Shift+T"), self)
        terminal_shortcut.activated.connect(lambda: self.open_app("terminal"))

    def _update_clock(self):
        self.clock_label.setText(datetime.now().strftime("%a  %d %b    %H:%M"))

    def show_launcher(self):
        dialog = LauncherDialog(self)
        if dialog.exec() and dialog.selected_app:
            self.open_app(dialog.selected_app)

    def show_session_menu(self):
        menu = QMenu(self)
        about = QAction("System information", self)
        about.triggered.connect(lambda: self.open_app("system"))
        exit_action = QAction("Exit LCDOS and return to Ubuntu", self)
        exit_action.triggered.connect(self.close)
        menu.addAction(about)
        menu.addSeparator()
        menu.addAction(exit_action)
        menu.exec(self.mapToGlobal(self.rect().topRight()))

    def show_desktop_menu(self, point):
        menu = QMenu(self)
        for label, app_id in [
            ("Open Terminal", "terminal"),
            ("Open Files", "files"),
            ("Open Text Editor", "notepad"),
            ("Open Web Browser", "browser"),
            ("System Information", "system"),
        ]:
            action = QAction(label, self)
            action.triggered.connect(lambda checked=False, key=app_id: self.open_app(key))
            menu.addAction(action)
        menu.addSeparator()
        exit_action = QAction("Exit LCDOS", self)
        exit_action.triggered.connect(self.close)
        menu.addAction(exit_action)
        menu.exec(self.workspace.mapToGlobal(point))

    def open_app(self, app_id):
        factories = {
            "browser": (BrowserWindow, "Web Browser"),
            "files": (FileManagerWindow, "Files"),
            "terminal": (TerminalWindow, "Terminal"),
            "notepad": (NotepadWindow, "Text Editor"),
            "calculator": (CalculatorWindow, "Calculator"),
            "system": (SystemInfoWindow, "System Information"),
        }
        if app_id not in factories:
            return None

        factory, title = factories[app_id]
        if app_id == "files":
            widget = factory(open_text_file=self.open_text_file)
        else:
            widget = factory()
        subwindow = self.workspace.addSubWindow(widget)
        subwindow.setWindowTitle(title)
        subwindow.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        subwindow.resize(self._default_window_size(app_id))
        subwindow.show()
        subwindow.setFocus()
        return subwindow

    def open_text_file(self, path):
        self.open_app("notepad")
        window = self.workspace.activeSubWindow()
        if window is not None:
            editor = window.widget()
            editor.path = __import__("pathlib").Path(path)
            editor.editor.setPlainText(editor.path.read_text(encoding="utf-8", errors="replace"))
            editor.editor.document().setModified(False)
            editor._update_title()

    def _default_window_size(self, app_id):
        sizes = {
            "browser": (1050, 680),
            "files": (760, 490),
            "terminal": (760, 430),
            "notepad": (700, 500),
            "calculator": (330, 420),
            "system": (560, 540),
        }
        width, height = sizes.get(app_id, (640, 420))
        available = self.workspace.viewport().size()
        return QSize(min(width, max(360, available.width() - 40)),
                     min(height, max(260, available.height() - 40)))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        QTimer.singleShot(0, self._position_desktop_icons)

    def _position_desktop_icons(self):
        for index, button in enumerate(self.desktop_icons):
            button.move(18 + (index // 3) * 100, 18 + (index % 3) * 82)

    def closeEvent(self, event):
        # Closing LCDOS never powers off or reboots the Ubuntu host.
        event.accept()
