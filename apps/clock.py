import sys
from pathlib import Path

# Allow importing from ../system
sys.path.append(str(Path(__file__).resolve().parent.parent))

from system.display import *

import pygame
from datetime import datetime

# -----------------------------
# App Information
# -----------------------------

APP_NAME = "Clock"
APP_VERSION = "2.1 Alpha 1"
APP_AUTHOR = "D3F4ULT"

# -----------------------------
# Pygame
# -----------------------------

pygame.init()

pygame.display.set_caption("LCD OS Clock")

screen = pygame.display.set_mode((250, 80))

clock = pygame.time.Clock()

# -----------------------------
# Startup
# -----------------------------

clear()

slide_in(
    center("Clock"),
    center("Loading...")
)

# -----------------------------
# Main Loop
# -----------------------------

running = True

while running:

    now = datetime.now()

    top_line = now.strftime("%H:%M:%S")
    bottom_line = now.strftime("%a %d %b")

    write(
        center(top_line),
        center(bottom_line)
    )

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

    clock.tick(10)

# -----------------------------
# Exit
# -----------------------------

shutdown()

pygame.quit()
