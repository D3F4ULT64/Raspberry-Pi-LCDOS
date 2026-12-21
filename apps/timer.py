import sys
from pathlib import Path

# Allow importing from ../system
sys.path.append(str(Path(__file__).resolve().parent.parent))

from system.display import *

import pygame
from time import time

try:
    from gpiozero import Buzzer
    buzzer = Buzzer(18)
except Exception:
    buzzer = None

# -----------------------------
# App Information
# -----------------------------

APP_NAME = "Timer"
APP_VERSION = "2.1 Alpha 1"
APP_AUTHOR = "D3F4ULT"

# -----------------------------
# Parse Arguments
# -----------------------------

minutes = 0
seconds = 10  # Default = 10 seconds

if len(sys.argv) > 1:

    value = sys.argv[1]

    if ":" in value:

        m, s = value.split(":")

        minutes = int(m)
        seconds = int(s)

    else:

        total_seconds = int(value)

        minutes = total_seconds // 60
        seconds = total_seconds % 60

total = minutes * 60 + seconds

# -----------------------------
# Pygame
# -----------------------------

pygame.init()

pygame.display.set_caption("LCD OS Timer")

screen = pygame.display.set_mode((250, 80))

clock = pygame.time.Clock()

# -----------------------------
# Startup
# -----------------------------

clear()

slide_in(
    center("Timer"),
    center(f"{minutes}:{seconds:02}")
)

start = time()

running = True
finished = False

# -----------------------------
# Main Loop
# -----------------------------

while running:

    elapsed = int(time() - start)
    remaining = total - elapsed

    if remaining <= 0:
        remaining = 0
        finished = True

    if not finished:

        mins = remaining // 60
        secs = remaining % 60

        write(
            center("Timer"),
            center(f"{mins}:{secs:02}")
        )

    else:

        write(
            center("TIME UP!"),
            center("ESC = Exit")
        )

        while running:

            # -------- First beep --------
            if buzzer:
                buzzer.on()
            pygame.time.wait(150)
            if buzzer:
                buzzer.off()

            pygame.time.wait(100)

            # -------- Second beep --------
            if buzzer:
                buzzer.on()
            pygame.time.wait(150)
            if buzzer:
                buzzer.off()

            pygame.time.wait(700)

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_ESCAPE:
                        running = False

        break

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

    clock.tick(10)

# -----------------------------
# Cleanup
# -----------------------------

if buzzer:
    buzzer.off()
    buzzer.close()

shutdown()

pygame.quit()
