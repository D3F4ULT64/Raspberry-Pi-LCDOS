import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame
from system.display import clear, write, center, slide_in, shutdown

APP_NAME = "System Info"
APP_VERSION = "1.0"


def cpu_temperature():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r", encoding="utf-8") as file:
            return float(file.read().strip()) / 1000
    except (OSError, ValueError):
        return None


def memory_usage():
    values = {}
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as file:
            for line in file:
                key, value = line.split(":", 1)
                values[key] = int(value.strip().split()[0])
        total = values["MemTotal"]
        available = values.get("MemAvailable", values.get("MemFree", 0))
        used = max(0, total - available)
        return used / 1024, total / 1024
    except (OSError, ValueError, KeyError):
        return None


def uptime_text():
    try:
        with open("/proc/uptime", "r", encoding="utf-8") as file:
            seconds = int(float(file.read().split()[0]))
        days, remainder = divmod(seconds, 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes = remainder // 60
        if days:
            return f"{days}d {hours}h {minutes}m"
        return f"{hours}h {minutes}m"
    except (OSError, ValueError, IndexError):
        return "Unavailable"


pygame.init()
pygame.display.set_caption("LCD OS System Info")
screen = pygame.display.set_mode((320, 140))
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 32)
small = pygame.font.SysFont(None, 22)

pages = ["cpu", "memory", "uptime"]
page = 0
running = True

clear()
slide_in(center("System Info"), center("Loading..."))

try:
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_RIGHT):
                    page = (page + 1) % len(pages)
                elif event.key == pygame.K_LEFT:
                    page = (page - 1) % len(pages)

        if pages[page] == "cpu":
            temp = cpu_temperature()
            top_line = "CPU temperature"
            value = f"{temp:.1f} C" if temp is not None else "Unavailable"
            detail = "Thermal sensor"
        elif pages[page] == "memory":
            memory = memory_usage()
            top_line = "Memory used"
            if memory:
                used, total = memory
                value = f"{used:.0f}/{total:.0f} MB"
                detail = f"{used / total * 100:.0f}% used" if total else "Unavailable"
            else:
                value = "Unavailable"
                detail = "Memory data"
        else:
            top_line = "System uptime"
            value = uptime_text()
            detail = "Since last boot"

        write(top_line, value)

        screen.fill((30, 28, 38))
        screen.blit(font.render("SYSTEM INFO", True, (240, 240, 240)), (12, 12))
        screen.blit(small.render(top_line, True, (100, 220, 180)), (12, 48))
        screen.blit(font.render(value[:22], True, (255, 220, 100)), (12, 76))
        screen.blit(small.render(detail + "  |  SPACE: next", True, (220, 220, 220)), (12, 116))
        pygame.display.flip()
        clock.tick(2)
finally:
    shutdown()
    pygame.quit()
