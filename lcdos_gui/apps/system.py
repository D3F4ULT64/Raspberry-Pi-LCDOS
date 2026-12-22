"""LCDOS System Centre and in-app updater."""

import queue
import subprocess
import threading
from pathlib import Path

import pygame

from .base import BaseApp
from ..theme import ACCENT, GREEN, MUTED, PANEL_DARK, TEXT, YELLOW, draw_button, draw_text
from ... import __version__


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class SystemApp(BaseApp):
    title = "System Centre"

    def __init__(self):
        self.status = "LCDOS " + __version__
        self.busy = False
        self.results = queue.Queue()

    def check_updates(self):
        if self.busy:
            return
        self.busy = True
        self.status = "Checking GitHub for updates..."

        def worker():
            try:
                result = subprocess.run(
                    ["git", "pull", "--ff-only", "origin", "main"],
                    cwd=str(PROJECT_ROOT),
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                message = (result.stdout + result.stderr).strip()
                if result.returncode == 0:
                    if "Already up to date" in message:
                        status = "LCDOS is already up to date."
                    else:
                        status = "Update downloaded. Restart LCDOS to use it."
                else:
                    status = "Update failed: " + (message[-250:] or "Git returned an error")
            except Exception as error:
                status = "Update failed: " + str(error)
            self.results.put(status)

        threading.Thread(target=worker, daemon=True).start()

    def handle_event(self, event, context):
        while True:
            try:
                self.status = self.results.get_nowait()
                self.busy = False
            except queue.Empty:
                break
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if pygame.Rect(18, 77, 200, 38).collidepoint(event.pos):
                self.check_updates()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            self.check_updates()

    def draw(self, surface, area, fonts):
        while True:
            try:
                self.status = self.results.get_nowait()
                self.busy = False
            except queue.Empty:
                break

        pygame.draw.rect(surface, PANEL_DARK, area)
        draw_text(surface, fonts["title"], "LCDOS System Centre", 14, 12, ACCENT)
        draw_text(surface, fonts["normal"], "Version: " + __version__, 18, 47, TEXT)
        draw_text(surface, fonts["small"], "Desktop components and system maintenance", 18, 63, MUTED)
        draw_button(surface, pygame.Rect(18, 77, 200, 38),
                    "Checking..." if self.busy else "CHECK FOR UPDATES",
                    fonts["normal"], active=True, disabled=self.busy)
        draw_text(surface, fonts["small"], self.status[:68], 18, 130,
                  YELLOW if self.busy else GREEN)
        draw_text(surface, fonts["small"], "Updates are downloaded from the configured Git branch.", 18, 170, MUTED)
        draw_text(surface, fonts["small"], "Restart LCDOS after an update before opening more apps.", 18, 190, MUTED)
