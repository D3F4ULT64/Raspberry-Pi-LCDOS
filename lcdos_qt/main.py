"""Start the LCDOS PySide6 desktop."""

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from . import __version__
from .desktop import LCDOSDesktop
from .theme import apply_theme


def run(fullscreen: bool = True) -> int:
    app = QApplication.instance() or QApplication([sys.argv[0]])
    app.setApplicationName("LCDOS")
    app.setApplicationVersion(__version__)
    app.setOrganizationName("D3F4ULT64")
    app.setQuitOnLastWindowClosed(True)
    app.setOverrideCursor(Qt.CursorShape.ArrowCursor)
    apply_theme(app)

    desktop = LCDOSDesktop()
    if fullscreen:
        desktop.showFullScreen()
    else:
        desktop.resize(1280, 800)
        desktop.show()
    return app.exec()
