import sys
from pathlib import Path

# Allow importing from ../system
sys.path.append(str(Path(__file__).resolve().parent.parent))

from system.display import *

import pygame
from time import sleep

# -----------------------------
# App Information
# -----------------------------

APP_NAME = "Car"
APP_VERSION = "2.1 Alpha 1"
APP_AUTHOR = "D3F4ULT"

# -----------------------------
# Pygame
# -----------------------------

pygame.init()

pygame.display.set_caption("LCD OS Car")

screen = pygame.display.set_mode((250, 80))

clock = pygame.time.Clock()

# -----------------------------
# Startup
# -----------------------------

clear()

slide_in(
    center("Car Demo"),
    center("Loading...")
)

# -----------------------------
# Car Sprite
# -----------------------------

CAR = "O=##=O"

# -----------------------------
# Main Loop
# -----------------------------

position = -len(CAR)

running = True

while running:

    line = [" "] * 16

    for i, c in enumerate(CAR):

        x = position + i

        if 0 <= x < 16:
            line[x] = c

    write(
        "".join(line),
        center("ESC = Exit")
    )

    position += 1

    if position > 16:
        position = -len(CAR)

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
