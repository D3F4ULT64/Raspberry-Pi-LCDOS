"""Shared LCDOS GUI dimensions, colours, fonts and drawing helpers."""

import pygame

WIDTH = 500
HEIGHT = 350
TASKBAR_HEIGHT = 38
CONTENT_HEIGHT = HEIGHT - TASKBAR_HEIGHT

BG = (25, 31, 43)
PANEL = (37, 46, 62)
PANEL_DARK = (18, 23, 33)
PANEL_LIGHT = (54, 66, 87)
ACCENT = (74, 166, 255)
ACCENT_DARK = (40, 112, 186)
TEXT = (236, 241, 249)
MUTED = (157, 171, 192)
GREEN = (101, 207, 151)
YELLOW = (244, 193, 93)
RED = (231, 105, 105)
BORDER = (71, 85, 108)


def create_fonts():
    return {
        "title": pygame.font.SysFont(None, 25),
        "normal": pygame.font.SysFont(None, 20),
        "small": pygame.font.SysFont(None, 16),
        "mono": pygame.font.SysFont("dejavusansmono", 15),
        "large": pygame.font.SysFont(None, 30),
    }


def draw_text(surface, font, text, x, y, color=TEXT):
    image = font.render(str(text), True, color)
    surface.blit(image, (x, y))
    return image.get_rect(topleft=(x, y))


def draw_button(surface, rect, label, font, active=False, disabled=False):
    fill = ACCENT_DARK if active else PANEL_LIGHT
    if disabled:
        fill = PANEL
    pygame.draw.rect(surface, fill, rect, border_radius=6)
    pygame.draw.rect(surface, BORDER, rect, 1, border_radius=6)
    image = font.render(str(label), True, MUTED if disabled else TEXT)
    surface.blit(image, image.get_rect(center=rect.center))


def wrap_text(font, text, max_width):
    """Wrap text to pixel width while preserving explicit blank lines."""
    output = []
    for paragraph in str(text).splitlines() or [""]:
        if not paragraph:
            output.append("")
            continue
        words = paragraph.split(" ")
        line = ""
        for word in words:
            candidate = word if not line else line + " " + word
            if font.size(candidate)[0] <= max_width or not line:
                line = candidate
            else:
                output.append(line)
                line = word
        output.append(line)
    return output
