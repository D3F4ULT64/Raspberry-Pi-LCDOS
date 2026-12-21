import sys
from pathlib import Path

# Allow importing from ../system
sys.path.append(str(Path(__file__).resolve().parent.parent))

from system.display import *

import pygame
import subprocess

# -----------------------------
# App Information
# -----------------------------

APP_NAME = "Monitor"
APP_VERSION = "2.1 Alpha 1"
APP_AUTHOR = "D3F4ULT"

# -----------------------------
# Pygame
# -----------------------------

pygame.init()

pygame.display.set_caption("LCD OS Monitor")

screen = pygame.display.set_mode((250, 80))

clock = pygame.time.Clock()

# -----------------------------
# Startup
# -----------------------------

clear()

slide_in(
    center("System"),
    center("Monitor")
)

# -----------------------------
# Functions
# -----------------------------

def cpu_temp():
    with open("/sys/class/thermal/thermal_zone0/temp") as f:
        return float(f.read()) / 1000


def cpu_usage():

    output = subprocess.check_output(
        ["top", "-bn1"]
    ).decode()

    for line in output.splitlines():

        if "Cpu(s)" in line:

            try:
                idle = line.split("id")[0]
                idle = idle.split()[-1]
                return 100 - float(idle)

            except Exception:
                return 0

    return 0


# -----------------------------
# Main Loop
# -----------------------------

running = True

while running:

    temp = cpu_temp()
    usage = cpu_usage()

    write(
        f"Heat:{temp:4.1f}C",
        f"CPU :{usage:4.1f}%"
    )

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

    clock.tick(2)

# -----------------------------
# Exit
# -----------------------------

shutdown()

pygame.quit()
