"""Raspberry Pi OS-inspired categorized Start menu."""

import pygame

from .theme import (
    ACCENT, BORDER, MUTED, PANEL, PANEL_DARK, PANEL_LIGHT, TEXT,
    draw_text,
)

CATEGORIES = {
    "Accessories": [
        ("Terminal", "terminal"),
        ("Notepad", "notepad"),
        ("Calculator", "calculator"),
        ("File Manager", "files"),
    ],
    "Internet": [
        ("Chromium Web Browser", "chromium"),
    ],
    "Programming": [
        ("Python Terminal", "terminal:python"),
        ("Thonny IDE", "external:thonny"),
        ("Recommended Software", "software"),
    ],
    "Education": [
        ("Thonny IDE", "external:thonny"),
        ("Recommended Software", "software"),
    ],
    "Games": [
        ("Snake", "classic:snake"),
        ("Dice", "classic:dice"),
        ("Car", "classic:car"),
    ],
    "System Tools": [
        ("System Centre", "system"),
        ("Recommended Software", "software"),
        ("Classic Apps", "classic_launcher"),
        ("System Monitor", "classic:monitor"),
        ("Network Status", "classic:network"),
        ("System Information", "classic:info"),
        ("Exit LCDOS", "exit"),
    ],
}

class StartMenu:
    def __init__(self):
        self.open = False
        self.category = "Accessories"
        self.rect = pygame.Rect(6, 0, 320, 290)

    def toggle(self):
        self.open = not self.open

    def close(self):
        self.open = False

    def _layout(self, surface):
        width, height = surface.get_size()
        self.rect.bottom = height - 40
        self.rect.x = 6
        return pygame.Rect(self.rect)

    def draw(self, surface, fonts):
        if not self.open:
            return

        rect = self._layout(surface)
        pygame.draw.rect(surface, PANEL_DARK, rect, border_radius=9)
        pygame.draw.rect(surface, BORDER, rect, 1, border_radius=9)
        draw_text(surface, fonts["title"], "LCDOS Applications", rect.x + 12, rect.y + 10, ACCENT)

        category_rect = pygame.Rect(rect.x + 8, rect.y + 43, 112, rect.height - 51)
        app_rect = pygame.Rect(rect.x + 126, rect.y + 43, rect.width - 134, rect.height - 51)
        pygame.draw.rect(surface, PANEL, category_rect, border_radius=6)
        pygame.draw.rect(surface, PANEL, app_rect, border_radius=6)

        category_y = category_rect.y + 6
        self.category_rects = {}
        for name in CATEGORIES:
            item_rect = pygame.Rect(category_rect.x + 4, category_y, category_rect.width - 8, 25)
            selected = name == self.category
            if selected:
                pygame.draw.rect(surface, ACCENT, item_rect, border_radius=4)
            draw_text(surface, fonts["small"], name, item_rect.x + 5, item_rect.y + 5,
                      TEXT if selected else MUTED)
            self.category_rects[name] = item_rect
            category_y += 28

        draw_text(surface, fonts["small"], self.category, app_rect.x + 8, app_rect.y + 7, ACCENT)
        self.app_rects = []
        item_y = app_rect.y + 29
        for label, app_id in CATEGORIES[self.category]:
            item_rect = pygame.Rect(app_rect.x + 5, item_y, app_rect.width - 10, 25)
            pygame.draw.rect(surface, PANEL_LIGHT, item_rect, border_radius=4)
            draw_text(surface, fonts["small"], label, item_rect.x + 6, item_rect.y + 5, TEXT)
            self.app_rects.append((item_rect, app_id))
            item_y += 28

        draw_text(surface, fonts["small"], "Choose a category, then an app", rect.x + 12,
                  rect.bottom - 18, MUTED)

    def handle_click(self, position, surface):
        if not self.open:
            return None

        rect = self._layout(surface)
        if not rect.collidepoint(position):
            self.close()
            return None

        for name, item_rect in getattr(self, "category_rects", {}).items():
            if item_rect.collidepoint(position):
                self.category = name
                return None

        for item_rect, app_id in getattr(self, "app_rects", []):
            if item_rect.collidepoint(position):
                self.close()
                return app_id
        return None
