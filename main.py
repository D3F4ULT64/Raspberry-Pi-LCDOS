import pygame
import subprocess
from pathlib import Path
import sys

# --------------------------
# Settings
# --------------------------

pygame.init()

WIDTH = 500
HEIGHT = 350

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("LCD OS v2.0")

font = pygame.font.SysFont(None, 34)
small = pygame.font.SysFont(None, 24)

clock = pygame.time.Clock()
VISIBLE_APPS = 6

# --------------------------
# Apps
# --------------------------

APP_DIR = Path.home() / "lcd_os" / "apps"

apps = sorted(
    app.stem
    for app in APP_DIR.glob("*.py")
)

selected = 0

running = True

# --------------------------
# Draw
# --------------------------

def draw():

    screen.fill((30, 30, 30))

    title = font.render(
        "LCD OS v2.0",
        True,
        (255, 255, 255)
    )

    screen.blit(title, (20, 15))

    pygame.draw.line(
        screen,
        (120,120,120),
        (20,55),
        (470,55),
        2
    )

    y = 80
    visible_start = max(0, min(selected - VISIBLE_APPS + 1, len(apps) - VISIBLE_APPS))

    if not apps:
        label = small.render("No apps found in ~/lcd_os/apps", True, (220, 220, 220))
        screen.blit(label, (40, y))

    for i in range(visible_start, min(visible_start + VISIBLE_APPS, len(apps))):
        app = apps[i]

        if i == selected:

            color = (255,255,0)
            text = "> " + app

        else:

            color = (220,220,220)
            text = "  " + app

        label = small.render(
            text,
            True,
            color
        )

        screen.blit(label,(40,y))

        y += 32

    if apps:
        range_text = small.render(
            f"Apps {visible_start + 1}-{min(visible_start + VISIBLE_APPS, len(apps))} of {len(apps)}",
            True,
            (150,150,150)
        )
        screen.blit(range_text, (20, 275))

    help1 = small.render("UP/DOWN = Move   ENTER = Launch", True, (150,150,150))
    help2 = small.render("ESC = Exit", True, (150,150,150))

    screen.blit(help1, (20, 310))
    screen.blit(help2, (370, 310))

    pygame.display.flip()
    # --------------------------
# Main Loop
# --------------------------

while running:

    draw()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            # Move Up
            if event.key == pygame.K_UP and apps:

                selected = (selected - 1) % len(apps)

            # Move Down
            elif event.key == pygame.K_DOWN and apps:

                selected = (selected + 1) % len(apps)

            # Launch App
            elif event.key == pygame.K_RETURN and apps:

                app = APP_DIR / (apps[selected] + ".py")

                # Hide launcher while app runs
                pygame.display.iconify()

                subprocess.run([
                    "python3",
                    str(app)
                ])

                # Bring launcher back
                screen = pygame.display.set_mode((WIDTH, HEIGHT))
                pygame.display.set_caption("LCD OS v2.0")

            # Exit LCD OS
            elif event.key == pygame.K_ESCAPE:

                running = False

    clock.tick(60)

pygame.quit()
sys.exit()
