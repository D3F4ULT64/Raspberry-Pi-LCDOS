"""Simple multiline text editor with safe save handling."""

from pathlib import Path

import pygame

from .base import BaseApp
from ..theme import ACCENT, GREEN, MUTED, PANEL_DARK, TEXT, YELLOW, draw_button, draw_text


class NotepadApp(BaseApp):
    title = "Notepad"

    def __init__(self):
        self.text = ""
        self.cursor = 0
        self.path = None
        self.dirty = False
        self.status = "Ctrl+N: New    Ctrl+S: Save"
        self.scroll_line = 0

    def open_file(self, path):
        path = Path(path)
        try:
            if path.stat().st_size > 500_000:
                raise ValueError("File is larger than 500 KB")
            content = path.read_text(encoding="utf-8")
            self.text = content
            self.cursor = len(content)
            self.path = path
            self.dirty = False
            self.status = "Opened " + path.name
            self.scroll_line = max(0, content.count("\n") - 12)
        except (OSError, UnicodeError, ValueError) as error:
            self.status = "Open failed: " + str(error)

    def new_file(self):
        if self.dirty:
            self.status = "Save your changes before creating a new note."
            return
        self.text = ""
        self.cursor = 0
        self.path = None
        self.dirty = False
        self.scroll_line = 0
        self.status = "New note"

    def save_file(self):
        try:
            if self.path is None:
                folder = Path.home() / "Documents"
                folder.mkdir(parents=True, exist_ok=True)
                self.path = folder / "Untitled.txt"
            home = Path.home().resolve()
            resolved = self.path.resolve()
            if resolved != home and home not in resolved.parents:
                raise PermissionError("Notepad only saves inside your home folder.")
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(self.text, encoding="utf-8")
            self.dirty = False
            self.status = "Saved " + self.path.name
        except OSError as error:
            self.status = "Save failed: " + str(error)

    def handle_event(self, event, context):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if pygame.Rect(340, 8, 68, 24).collidepoint(event.pos):
                self.new_file()
            elif pygame.Rect(416, 8, 70, 24).collidepoint(event.pos):
                self.save_file()
            return

        if event.type == pygame.TEXTINPUT:
            self.text = self.text[:self.cursor] + event.text + self.text[self.cursor:]
            self.cursor += len(event.text)
            self.dirty = True
            return

        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_s and event.mod & pygame.KMOD_CTRL:
            self.save_file()
        elif event.key == pygame.K_n and event.mod & pygame.KMOD_CTRL:
            self.new_file()
        elif event.key == pygame.K_BACKSPACE and self.cursor:
            self.text = self.text[:self.cursor - 1] + self.text[self.cursor:]
            self.cursor -= 1
            self.dirty = True
        elif event.key == pygame.K_DELETE and self.cursor < len(self.text):
            self.text = self.text[:self.cursor] + self.text[self.cursor + 1:]
            self.dirty = True
        elif event.key == pygame.K_RETURN:
            self.text = self.text[:self.cursor] + "\n" + self.text[self.cursor:]
            self.cursor += 1
            self.dirty = True
        elif event.key == pygame.K_LEFT:
            self.cursor = max(0, self.cursor - 1)
        elif event.key == pygame.K_RIGHT:
            self.cursor = min(len(self.text), self.cursor + 1)
        elif event.key == pygame.K_HOME:
            self.cursor = self.text.rfind("\n", 0, self.cursor) + 1
        elif event.key == pygame.K_END:
            end = self.text.find("\n", self.cursor)
            self.cursor = len(self.text) if end < 0 else end
        elif event.key in (pygame.K_UP, pygame.K_DOWN):
            before = self.text[:self.cursor].split("\n")
            row, column = len(before) - 1, len(before[-1])
            lines = self.text.split("\n")
            target = max(0, row - 1) if event.key == pygame.K_UP else min(len(lines) - 1, row + 1)
            self.cursor = sum(len(line) + 1 for line in lines[:target]) + min(column, len(lines[target]))

    def draw(self, surface, area, fonts):
        pygame.draw.rect(surface, PANEL_DARK, area)
        pygame.draw.rect(surface, (10, 14, 21), (8, 40, area.width - 16, area.height - 64), border_radius=5)
        name = self.path.name if self.path else "Untitled.txt"
        draw_text(surface, fonts["title"], name + (" *" if self.dirty else ""), 12, 10, ACCENT)
        draw_button(surface, pygame.Rect(340, 8, 68, 24), "NEW", fonts["small"])
        draw_button(surface, pygame.Rect(416, 8, 70, 24), "SAVE", fonts["small"])

        lines = self.text.split("\n")
        cursor_row = self.text[:self.cursor].count("\n")
        cursor_col = len(self.text[:self.cursor].rsplit("\n", 1)[-1])
        self.scroll_line = max(0, min(self.scroll_line, max(0, len(lines) - 13)))
        if cursor_row < self.scroll_line:
            self.scroll_line = cursor_row
        elif cursor_row >= self.scroll_line + 13:
            self.scroll_line = cursor_row - 12

        y = 47
        for row in range(self.scroll_line, min(len(lines), self.scroll_line + 13)):
            draw_text(surface, fonts["small"], f"{row + 1:02}", 14, y, MUTED)
            line = lines[row]
            draw_text(surface, fonts["mono"], line[:55], 43, y, TEXT)
            if row == cursor_row:
                caret_x = 43 + fonts["mono"].size(line[:cursor_col][-55:])[0]
                pygame.draw.line(surface, ACCENT, (caret_x, y), (caret_x, y + 15), 1)
            y += 18

        draw_text(surface, fonts["small"], self.status[:65], 12, area.bottom - 17,
                  YELLOW if self.dirty else GREEN)
