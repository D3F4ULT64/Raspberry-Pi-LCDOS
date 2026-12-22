"""Home-folder file manager. The LCDOS installation tree is hidden."""

from pathlib import Path
import subprocess

import pygame

from .base import BaseApp
from ..theme import ACCENT, MUTED, PANEL_DARK, TEXT, draw_button, draw_text


class FileManagerApp(BaseApp):
    title = "File Manager"
    TEXT_EXTENSIONS = {".txt", ".md", ".py", ".json", ".sh", ".log", ".ini", ".csv", ".yaml", ".yml"}

    def __init__(self, system_root, open_text_file):
        self.system_root = Path(system_root).resolve()
        self.open_text_file = open_text_file
        self.home = Path.home().resolve()
        self.folder = self.home
        self.entries = []
        self.selected = 0
        self.scroll = 0
        self.status = ""
        self.refresh()

    def _visible(self, path):
        try:
            resolved = path.resolve()
            if resolved == self.system_root or self.system_root in resolved.parents:
                return False
            return resolved == self.home or self.home in resolved.parents
        except OSError:
            return False

    def refresh(self):
        entries = []
        try:
            for path in self.folder.iterdir():
                if path.name.startswith(".") or not self._visible(path):
                    continue
                entries.append(path)
            entries.sort(key=lambda path: (not path.is_dir(), path.name.lower()))
            self.entries = entries
            self.status = str(len(entries)) + " items"
        except OSError as error:
            self.entries = []
            self.status = "Cannot read folder: " + str(error)
        self.selected = min(self.selected, max(0, len(self.entries) - 1))
        self.scroll = 0

    def _open_selected(self):
        if not self.entries:
            return
        path = self.entries[self.selected]
        if path.is_dir():
            self.folder = path.resolve()
            self.refresh()
        elif path.suffix.lower() in self.TEXT_EXTENSIONS:
            self.open_text_file(path)
            self.status = "Opened " + path.name
        else:
            try:
                subprocess.Popen(["xdg-open", str(path)], start_new_session=True)
                self.status = "Opened " + path.name
            except OSError as error:
                self.status = "Could not open: " + str(error)

    def handle_event(self, event, context):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if pygame.Rect(420, 8, 68, 24).collidepoint(event.pos):
                if self.folder != self.home:
                    self.folder = self.folder.parent
                    self.refresh()
                return
            if 43 <= event.pos[1] < 285:
                index = self.scroll + (event.pos[1] - 43) // 19
                if 0 <= index < len(self.entries):
                    self.selected = index
                    self._open_selected()
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll = max(0, min(max(0, len(self.entries) - 12), self.scroll - event.y))
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected = max(0, self.selected - 1)
                if self.selected < self.scroll:
                    self.scroll = self.selected
            elif event.key == pygame.K_DOWN:
                self.selected = min(max(0, len(self.entries) - 1), self.selected + 1)
                if self.selected >= self.scroll + 12:
                    self.scroll = self.selected - 11
            elif event.key == pygame.K_RETURN:
                self._open_selected()
            elif event.key == pygame.K_BACKSPACE and self.folder != self.home:
                self.folder = self.folder.parent
                self.refresh()

    def draw(self, surface, area, fonts):
        pygame.draw.rect(surface, PANEL_DARK, area)
        path_text = str(self.folder)
        if len(path_text) > 58:
            path_text = "..." + path_text[-55:]
        draw_text(surface, fonts["title"], "File Manager", 12, 9, ACCENT)
        draw_text(surface, fonts["small"], path_text, 12, 31, MUTED)
        draw_button(surface, pygame.Rect(420, 8, 68, 24), "UP", fonts["small"], disabled=self.folder == self.home)
        pygame.draw.rect(surface, (10, 14, 21), (9, 53, area.width - 18, 237), border_radius=5)
        y = 60
        for index, path in enumerate(self.entries[self.scroll:self.scroll + 12], start=self.scroll):
            selected = index == self.selected
            label = ("[DIR] " if path.is_dir() else "       ") + path.name
            draw_text(surface, fonts["small"], label[:60], 17, y, ACCENT if selected else TEXT)
            y += 19
        draw_text(surface, fonts["small"], self.status[:68] + "  |  Enter opens", 12, area.bottom - 17, MUTED)
