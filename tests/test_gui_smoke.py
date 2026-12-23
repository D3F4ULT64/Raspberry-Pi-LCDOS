import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from lcdos_gui.theme import CONTENT_HEIGHT, WIDTH, create_fonts
from lcdos_gui.taskbar import draw_taskbar
from lcdos_gui.start_menu import StartMenu
from lcdos_gui.apps.terminal import TerminalApp
from lcdos_gui.apps.notepad import NotepadApp
from lcdos_gui.apps.calculator import CalculatorApp
from lcdos_gui.apps.file_manager import FileManagerApp
from lcdos_gui.apps.recommended import RecommendedSoftwareApp
from lcdos_gui.apps.system import SystemApp
from lcdos_gui.apps.classic import ClassicAppsApp


class GuiSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1, 1))
        cls.surface = pygame.Surface((WIDTH, 350))
        cls.area = pygame.Rect(0, 0, WIDTH, CONTENT_HEIGHT)
        cls.fonts = create_fonts()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_every_internal_app_can_draw(self):
        apps = [
            TerminalApp(),
            NotepadApp(),
            CalculatorApp(),
            FileManagerApp(os.path.join(os.getcwd(), "apps"), lambda path: None),
            RecommendedSoftwareApp(),
            SystemApp(),
            ClassicAppsApp(os.path.join(os.getcwd(), "apps"), lambda app_id: None),
        ]
        for app in apps:
            with self.subTest(app=app.title):
                app.draw(self.surface, self.area, self.fonts)

    def test_start_menu_and_taskbar_can_draw(self):
        menu = StartMenu()
        menu.open = True
        menu.draw(self.surface, self.fonts)
        buttons = draw_taskbar(self.surface, self.fonts, "terminal")
        self.assertIn("start", buttons)
        self.assertIn("chromium", buttons)
        self.assertIn("exit", buttons)
        self.assertLess(buttons["exit"].right, WIDTH - 4)
        self.assertGreaterEqual(buttons["exit"].left, buttons["software"].right)

    def test_start_menu_offers_exit(self):
        from lcdos_gui.start_menu import CATEGORIES
        self.assertIn(("Exit LCDOS", "exit"), CATEGORIES["System Tools"])


if __name__ == "__main__":
    unittest.main()
