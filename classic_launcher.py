import subprocess
import sys
from pathlib import Path

import pygame

VERSION = "2.1 Alpha 1"
WIDTH = 500
HEIGHT = 350
VISIBLE_APPS = 6
APP_DIR = Path(__file__).resolve().parent / "apps"


def load_apps():
    return sorted(
        path.stem
        for path in APP_DIR.glob("*.py")
        if path.is_file() and not path.stem.startswith("_")
    )


def create_display():
    pygame.init()
    display = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"LCDOS Classic Apps - v{VERSION}")
    title_font = pygame.font.SysFont(None, 34)
    item_font = pygame.font.SysFont(None, 24)
    tick_clock = pygame.time.Clock()
    return display, title_font, item_font, tick_clock


def draw(display, title_font, item_font, apps, selected, status_message):
    display.fill((30, 30, 30))
    title = title_font.render(f"LCDOS Classic Apps - v{VERSION}", True, (255, 255, 255))
    display.blit(title, (20, 15))
    pygame.draw.line(display, (120, 120, 120), (20, 55), (470, 55), 2)
    visible_start = max(0, min(selected - VISIBLE_APPS + 1, len(apps) - VISIBLE_APPS))

    if not apps:
        display.blit(item_font.render("No apps found in apps/", True, (220, 220, 220)), (40, 80))

    y = 80
    for index in range(visible_start, min(visible_start + VISIBLE_APPS, len(apps))):
        name = apps[index]
        label = item_font.render(("> " if index == selected else "  ") + name, True,
                                 (255, 255, 0) if index == selected else (220, 220, 220))
        display.blit(label, (40, y))
        y += 32

    if status_message:
        display.blit(item_font.render(status_message[:42], True, (255, 170, 100)), (20, 246))
    display.blit(item_font.render("UP/DOWN = Move   ENTER = Launch", True, (150, 150, 150)), (20, 310))
    display.blit(item_font.render("ESC = Back", True, (150, 150, 150)), (370, 310))
    pygame.display.flip()


def main():
    apps = load_apps()
    selected = 0
    status_message = ""
    screen, font, small, clock = create_display()
    running = True

    try:
        while running:
            draw(screen, font, small, apps, selected, status_message)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP and apps:
                        selected = (selected - 1) % len(apps)
                        status_message = ""
                    elif event.key == pygame.K_DOWN and apps:
                        selected = (selected + 1) % len(apps)
                        status_message = ""
                    elif event.key == pygame.K_RETURN and apps:
                        app_path = APP_DIR / (apps[selected] + ".py")
                        pygame.quit()
                        try:
                            result = subprocess.run([sys.executable, str(app_path)],
                                                   cwd=str(APP_DIR.parent), check=False)
                            status_message = f"App exited with code {result.returncode}" if result.returncode else ""
                        except OSError as error:
                            status_message = str(error)
                        screen, font, small, clock = create_display()
                        apps = load_apps()
                        if apps:
                            selected = min(selected, len(apps) - 1)
                        pygame.event.clear()
                    elif event.key == pygame.K_ESCAPE:
                        running = False
            clock.tick(60)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
