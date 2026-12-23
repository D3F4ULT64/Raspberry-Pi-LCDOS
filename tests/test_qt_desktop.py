import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMdiSubWindow

from lcdos_qt.desktop import LCDOSDesktop
from lcdos_qt.launcher import APP_ENTRIES, LauncherDialog
from lcdos_qt.apps.browser import url_for_input
from lcdos_qt.apps.calculator import calculate


class QtDesktopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication(["lcdos-tests"])

    def test_launcher_lists_builtin_apps(self):
        ids = {entry[1] for entry in APP_ENTRIES}
        self.assertTrue(
            {"files", "terminal", "notepad", "calculator", "system", "browser"}.issubset(ids)
        )
        dialog = LauncherDialog()
        self.assertEqual(dialog.list.count(), len(APP_ENTRIES))
        dialog.close()

    def test_browser_address_bar_supports_urls_and_searches(self):
        self.assertEqual(url_for_input("example.com").toString(), "https://example.com")
        self.assertEqual(
            url_for_input("http://localhost:8123").toString(),
            "http://localhost:8123",
        )
        self.assertEqual(
            url_for_input("raspberry pi 5").toString(),
            "https://www.google.com/search?q=raspberry+pi+5",
        )

    def test_desktop_opens_internal_qt_windows(self):
        desktop = LCDOSDesktop()
        for app_id in ("files", "terminal", "notepad", "calculator", "system"):
            window = desktop.open_app(app_id)
            self.assertIsInstance(window, QMdiSubWindow)
        self.assertEqual(len(desktop.workspace.subWindowList()), 5)
        desktop.close()

    def test_calculator_uses_restricted_arithmetic(self):
        self.assertEqual(calculate("2 + 3 * 4"), 14)
        with self.assertRaises(ValueError):
            calculate("__import__('os').system('echo unsafe')")


if __name__ == "__main__":
    unittest.main()
