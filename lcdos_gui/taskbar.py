"""Bottom taskbar, pinned application launchers and desktop exit control."""

from datetime import datetime

import pygame

from .theme import (
    ACCENT, BORDER, MUTED, PANEL_DARK, PANEL_LIGHT, TASKBAR_HEIGHT,
    TEXT,
)

PINNED_APPS = [
    ("terminal", "Term"),
    ("notepad", "Note"),
    ("calculator", "Calc"),
    ("files", "Files"),
    ("chromium", "Web"),
    ("software", "Apps"),
]


def draw_taskbar(surface, fonts, active_app):
    width, height = surface.get_size()
    top = height - TASKBAR_HEIGHT
    pygame.draw.rect(surface, PANEL_DARK, (0, top, width, TASKBAR_HEIGHT))
    pygame.draw.line(surface, BORDER, (0, top), (width, top), 1)

    start_rect = pygame.Rect(5, top + 4, 55, TASKBAR_HEIGHT - 8)
    pygame.draw.rect(surface, ACCENT, start_rect, border_radius=6)
    start_label = fonts["small"].render("START", True, (255, 255, 255))
    surface.blit(start_label, start_label.get_rect(center=start_rect.center))

    buttons = {"start": start_rect}
    x = 64
    button_width = 44
    for app_id, label in PINNED_APPS:
        rect = pygame.Rect(x, top + 4, button_width, TASKBAR_HEIGHT - 8)
        active = active_app == app_id
        pygame.draw.rect(
            surface,
            ACCENT if active else PANEL_LIGHT,
            rect,
            border_radius=5,
        )
        if active:
            pygame.draw.rect(surface, (130, 200, 255), rect, 1, border_radius=5)
        image = fonts["small"].render(label, True, TEXT)
        surface.blit(image, image.get_rect(center=rect.center))
        buttons[app_id] = rect
        x += button_width + 3

    # Keep Exit permanently visible: users must never need the terminal to
    # escape the LCDOS desktop and return to the desktop session underneath.
    exit_rect = pygame.Rect(350, top + 4, 48, TASKBAR_HEIGHT - 8)
    pygame.draw.rect(surface, (125, 48, 55), exit_rect, border_radius=5)
    pygame.draw.rect(surface, BORDER, exit_rect, 1, border_radius=5)
    exit_label = fonts["small"].render("EXIT", True, TEXT)
    surface.blit(exit_label, exit_label.get_rect(center=exit_rect.center))
    buttons["exit"] = exit_rect

    clock_rect = pygame.Rect(width - 94, top + 3, 90, TASKBAR_HEIGHT - 6)
    clock_text = fonts["small"].render(datetime.now().strftime("%H:%M"), True, MUTED)
    surface.blit(clock_text, clock_text.get_rect(center=clock_rect.center))
    return buttons
