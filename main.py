import json
import subprocess
import sys
from pathlib import Path

import pygame

VERSION = "2.1 Alpha 1"
WIDTH = 500
HEIGHT = 350
VISIBLE_APPS = 6
PROJECT_DIR = Path(__file__).resolve().parent
CONFIG_FILE = PROJECT_DIR / "config.json"
APP_DIR = Path.home() / "lcd_os" / "apps"


def run_boot_animation():
    """Run the optional I2C LCD boot animation before opening the launcher."""
    try:
        config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        # Keep the default boot experience when the config file is unavailable.
        config = {}

    if not config.get("boot_animation", True):
        return

    try:
        import boot
    except Exception as error:
        print(f"Boot animation unavailable: {error}", file=sys.stderr)
        return

    try:
        boot.boot_animation(sound=config.get("boot_sound", True))
    except Exception as error:
        print(f"Boot animation unavailable: {error}", file=sys.stderr)
    finally:
        # Release I2C and GPIO resources before the launcher or an app uses them.
        try:
            boot.lcd.close(clear=True)
        except Exception:
            try:
                boot.lcd.clear()
            except Exception:
                pass

        try:
            boot.buzzer.close()
        except Exception:
            pass


def load_apps():
    return sorted(
        path.stem
        for path in APP_DIR.glob("*.py")
        if path.is_file() and not path.stem.startswith("_")
    )


def create_display():
    pygame.init()
    display = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"LCD OS v{VERSION}")
    title_font = pygame.font.SysFont(None, 34)
    item_font = pygame.font.SysFont(None, 24)
    tick_clock = pygame.time.Clock()
    return display, title_font, item_font, tick_clock


def draw(display, title_font, item_font, apps, selected, status_message):
    display.fill((30, 30, 30))
    title = title_font.render(f"LCD OS v{VERSION}", True, (255, 255, 255))
    display.blit(title, (20, 15))

    pygame.draw.line(display, (120, 120, 120), (20, 55), (470, 55), 2)
    visible_start = max(0, min(selected - VISIBLE_APPS + 1, len(apps) - VISIBLE_APPS))

    if not apps:
        label = item_font.render("No apps found in ~/lcd_os/apps", True, (220, 220, 220))
        display.blit(label, (40, 80))

    y = 80
    for index in range(visible_start, min(visible_start + VISIBLE_APPS, len(apps))):
        name = apps[index]
        is_selected = index == selected
        label_text = ("> " if is_selected else "  ") + name
        label = item_font.render(
            label_text,
            True,
            (255, 255, 0) if is_selected else (220, 220, 220),
        )
        display.blit(label, (40, y))
        y += 32

    if apps:
        range_text = item_font.render(
            f"Apps {visible_start + 1}-{min(visible_start + VISIBLE_APPS, len(apps))} of {len(apps)}",
            True,
            (150, 150, 150),
        )
        display.blit(range_text, (20, 275))

    if status_message:
        display.blit(item_font.render(status_message[:42], True, (255, 170, 100)), (20, 246))

    display.blit(item_font.render("UP/DOWN = Move   ENTER = Launch", True, (150, 150, 150)), (20, 310))
    display.blit(item_font.render("ESC = Exit", True, (150, 150, 150)), (370, 310))
    pygame.display.flip()


def launch_app(app_path):
    # Release SDL's framebuffer/DRM display before starting another Pygame
    # process. iconify() only makes sense in a desktop window manager and can
    # leave console/framebuffer sessions stuck.
    pygame.quit()
    try:
        return subprocess.run(
            [sys.executable, str(app_path)],
            cwd=str(APP_DIR.parent),
            check=False,
        ).returncode
    except OSError as error:
        print(f"Could not launch {app_path.name}: {error}", file=sys.stderr)
        return -1
    finally:
        # Restore LCD OS even when the app exits with an error.
        global screen, font, small, clock
        screen, font, small, clock = create_display()
        pygame.event.clear()


apps = load_apps()
selected = 0
status_message = ""

# Show the hardware LCD boot sequence before initializing the Pygame launcher.
run_boot_animation()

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
                    status_message = ""
                    return_code = launch_app(app_path)
                    apps = load_apps()
                    if apps:
                        selected = min(selected, len(apps) - 1)
                    if return_code:
                        status_message = f"App exited with code {return_code}"
                elif event.key == pygame.K_ESCAPE:
                    running = False

        clock.tick(60)
finally:
    pygame.quit()
