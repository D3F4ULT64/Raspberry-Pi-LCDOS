"""Recommended Software installer for Raspberry Pi OS / Debian."""

import queue
import shutil
import subprocess
import threading

import pygame

from .base import BaseApp
from ..theme import ACCENT, GREEN, MUTED, PANEL, PANEL_DARK, TEXT, YELLOW, draw_button, draw_text

SOFTWARE = [
    {"name": "Chromium", "package": "chromium", "category": "Internet",
     "description": "Chromium web browser", "command": "chromium"},
    {"name": "Thonny", "package": "thonny", "category": "Programming",
     "description": "Beginner-friendly Python IDE", "command": "thonny"},
    {"name": "Geany", "package": "geany", "category": "Programming",
     "description": "Lightweight code editor", "command": "geany"},
    {"name": "Git", "package": "git", "category": "Programming",
     "description": "Version control tools", "command": "git"},
    {"name": "VLC", "package": "vlc", "category": "Multimedia",
     "description": "Media player", "command": "vlc"},
    {"name": "Audacity", "package": "audacity", "category": "Multimedia",
     "description": "Audio editor", "command": "audacity"},
    {"name": "htop", "package": "htop", "category": "System",
     "description": "Interactive process monitor", "command": "htop"},
    {"name": "GParted", "package": "gparted", "category": "System",
     "description": "Disk partition editor", "command": "gparted"},
]


class RecommendedSoftwareApp(BaseApp):
    title = "Recommended Software"

    def __init__(self):
        self.categories = ["Internet", "Programming", "Multimedia", "System"]
        self.category = "Internet"
        self.items = []
        self.selected = 0
        self.status = "Choose software, then select Install."
        self.busy = False
        self.results = queue.Queue()
        self.refresh_items()

    def refresh_items(self):
        self.items = [item for item in SOFTWARE if item["category"] == self.category]
        self.selected = min(self.selected, max(0, len(self.items) - 1))

    def install_selected(self):
        if self.busy or not self.items:
            return
        item = self.items[self.selected]
        pkexec = shutil.which("pkexec")
        if not pkexec:
            self.status = "pkexec is unavailable. Use Shell: sudo apt install " + item["package"]
            return

        self.busy = True
        self.status = "Opening administrator prompt for " + item["name"] + "..."

        def worker():
            try:
                completed = subprocess.run(
                    [pkexec, "apt-get", "install", "-y", item["package"]],
                    capture_output=True,
                    text=True,
                    timeout=900,
                )
                output = (completed.stdout + completed.stderr).strip()
                if completed.returncode == 0:
                    message = item["name"] + " installed successfully."
                else:
                    message = "Installation failed: " + (output[-240:] or "installer returned an error")
            except subprocess.TimeoutExpired:
                message = "Installation timed out."
            except Exception as error:
                message = "Installation failed: " + str(error)
            self.results.put(message)

        threading.Thread(target=worker, daemon=True).start()

    def handle_event(self, event, context):
        while True:
            try:
                self.status = self.results.get_nowait()
                self.busy = False
            except queue.Empty:
                break

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, category in enumerate(self.categories):
                rect = pygame.Rect(10 + index * 121, 43, 113, 25)
                if rect.collidepoint(event.pos):
                    self.category = category
                    self.selected = 0
                    self.refresh_items()
                    return
            for index, item in enumerate(self.items):
                rect = pygame.Rect(14, 80 + index * 43, 472, 38)
                if rect.collidepoint(event.pos):
                    self.selected = index
                    return
            if pygame.Rect(365, 268, 120, 30).collidepoint(event.pos):
                self.install_selected()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected = max(0, self.selected - 1)
            elif event.key == pygame.K_DOWN:
                self.selected = min(max(0, len(self.items) - 1), self.selected + 1)
            elif event.key == pygame.K_RETURN:
                self.install_selected()

    def draw(self, surface, area, fonts):
        while True:
            try:
                self.status = self.results.get_nowait()
                self.busy = False
            except queue.Empty:
                break

        pygame.draw.rect(surface, PANEL_DARK, area)
        draw_text(surface, fonts["title"], "Recommended Software", 12, 10, ACCENT)
        for index, category in enumerate(self.categories):
            rect = pygame.Rect(10 + index * 121, 43, 113, 25)
            draw_button(surface, rect, category, fonts["small"], active=category == self.category)

        for index, item in enumerate(self.items):
            rect = pygame.Rect(14, 80 + index * 43, 472, 38)
            selected = index == self.selected
            pygame.draw.rect(surface, PANEL if selected else (23, 29, 41), rect, border_radius=5)
            draw_text(surface, fonts["normal"], item["name"], 23, rect.y + 4,
                      ACCENT if selected else TEXT)
            draw_text(surface, fonts["small"], item["description"] + "  (" + item["package"] + ")",
                      23, rect.y + 22, MUTED)

        draw_button(surface, pygame.Rect(365, 268, 120, 30), "Installing..." if self.busy else "INSTALL",
                    fonts["normal"], active=True, disabled=self.busy)
        draw_text(surface, fonts["small"], self.status[:65], 12, 309,
                  YELLOW if self.busy else GREEN)
