"""Launcher for the original LCDOS utilities."""

from pathlib import Path

import pygame

from .base import BaseApp
from ..theme import ACCENT, MUTED, PANEL_DARK, TEXT, draw_text


CLASSIC_APPS = [
    ("Snake", "snake"),
    ("Dice", "dice"),
    ("Car", "car"),
    ("Clock", "clock"),
    ("Stopwatch", "stopwatch"),
    ("Timer", "timer"),
    ("System Monitor", "monitor"),
    ("Network Status", "network"),
    ("System Information", "info"),
]


class ClassicAppsApp(BaseApp):
    title = "Classic LCDOS Apps"

    def __init__(self, apps_directory, launch_callback):
        self.apps_directory = Path(apps_directory)
        self.launch_callback = launch_callback
        self.available = [
            (label, app_id)
            for label, app_id in CLASSIC_APPS
            if (self.apps_directory / (app_id + ".py")).is_file()
        ]
        self.selected = 0
        self.status = "Choose a classic LCDOS utility."

    def handle_event(self, event, context):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, (label, app_id) in enumerate(self.available):
                rect = pygame.Rect(18, 48 + index * 27, 460, 24)
                if rect.collidepoint(event.pos):
                    self.selected = index
                    self.launch_callback(app_id)
                    return
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected = max(0, self.selected - 1)
            elif event.key == pygame.K_DOWN:
                self.selected = min(max(0, len(self.available) - 1), self.selected + 1)
            elif event.key == pygame.K_RETURN and self.available:
                self.launch_callback(self.available[self.selected][1])

    def draw(self, surface, area, fonts):
        pygame.draw.rect(surface, PANEL_DARK, area)
        draw_text(surface, fonts["title"], "Classic LCDOS Apps", 14, 10, ACCENT)
        if not self.available:
            draw_text(surface, fonts["normal"], "No classic apps were found.", 18, 55, MUTED)
        for index, (label, _app_id) in enumerate(self.available):
            rect = pygame.Rect(18, 48 + index * 27, 460, 24)
            selected = index == self.selected
            if selected:
                pygame.draw.rect(surface, (48, 66, 91), rect, border_radius=4)
            draw_text(surface, fonts["normal"], label, 26, rect.y + 4,
                      ACCENT if selected else TEXT)
        draw_text(surface, fonts["small"], self.status, 14, area.bottom - 17, MUTED)
