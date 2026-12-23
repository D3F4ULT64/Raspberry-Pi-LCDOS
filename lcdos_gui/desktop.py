"""LCDOS desktop, application switching, Start menu and taskbar."""

import shutil
import subprocess
import sys
from pathlib import Path

import pygame

from . import __version__
from .theme import (
    ACCENT, BG, CONTENT_HEIGHT, HEIGHT, MUTED, PANEL, PANEL_LIGHT, TEXT,
    WIDTH, create_fonts, draw_text,
)
from .taskbar import draw_taskbar
from .start_menu import StartMenu
from .apps.terminal import TerminalApp
from .apps.notepad import NotepadApp
from .apps.calculator import CalculatorApp
from .apps.file_manager import FileManagerApp
from .apps.browser import launch_chromium
from .apps.recommended import RecommendedSoftwareApp
from .apps.system import SystemApp
from .apps.classic import ClassicAppsApp

ROOT_DIR = Path(__file__).resolve().parents[1]
APPS_DIR = ROOT_DIR / "apps"


def run():
    pygame.init()
    pygame.key.start_text_input()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("LCDOS v" + __version__)
    clock = pygame.time.Clock()
    fonts = create_fonts()
    content_area = pygame.Rect(0, 0, WIDTH, CONTENT_HEIGHT)

    status = "Welcome to LCDOS"
    active_id = "home"
    start_menu = StartMenu()
    apps = {}
    running = True

    def set_status(message):
        nonlocal status
        status = str(message)

    def launch_classic(app_id):
        path = APPS_DIR / (app_id + ".py")
        if not path.is_file():
            set_status("Classic app not found: " + app_id)
            return
        try:
            subprocess.Popen(
                [sys.executable, str(path)],
                cwd=str(ROOT_DIR),
                start_new_session=True,
            )
            set_status(path.stem.capitalize() + " launched.")
        except OSError as error:
            set_status("Could not launch app: " + str(error))

    def open_app(app_id):
        nonlocal active_id, running
        start_menu.close()

        if app_id == "exit":
            running = False
            return

        if app_id == "chromium":
            ok, message = launch_chromium()
            set_status(message)
            if ok:
                active_id = "home"
            else:
                active_id = "software"
                if "software" not in apps:
                    apps["software"] = RecommendedSoftwareApp()
            return

        if app_id == "terminal:python":
            if "terminal" not in apps:
                apps["terminal"] = TerminalApp()
            apps["terminal"].mode = "python"
            active_id = "terminal"
            return

        if app_id.startswith("classic:"):
            launch_classic(app_id.split(":", 1)[1])
            active_id = "home"
            return

        if app_id.startswith("external:"):
            command = app_id.split(":", 1)[1]
            executable = shutil.which(command)
            if not executable:
                set_status(command + " is not installed. Try Recommended Software.")
                active_id = "software"
                if "software" not in apps:
                    apps["software"] = RecommendedSoftwareApp()
                return
            try:
                subprocess.Popen([executable], start_new_session=True)
                set_status(command + " launched.")
            except OSError as error:
                set_status("Could not launch " + command + ": " + str(error))
            active_id = "home"
            return

        if app_id == "classic_launcher":
            if app_id not in apps:
                apps[app_id] = ClassicAppsApp(APPS_DIR, launch_classic)
        elif app_id == "files":
            if app_id not in apps:
                apps[app_id] = FileManagerApp(ROOT_DIR, open_text_file)
        elif app_id == "terminal":
            if app_id not in apps:
                apps[app_id] = TerminalApp()
        elif app_id == "notepad":
            if app_id not in apps:
                apps[app_id] = NotepadApp()
        elif app_id == "calculator":
            if app_id not in apps:
                apps[app_id] = CalculatorApp()
        elif app_id == "software":
            if app_id not in apps:
                apps[app_id] = RecommendedSoftwareApp()
        elif app_id == "system":
            if app_id not in apps:
                apps[app_id] = SystemApp()
        else:
            set_status("Unknown application: " + app_id)
            return

        active_id = app_id
        app = apps[app_id]
        if hasattr(app, "on_open"):
            app.on_open()

    def open_text_file(path):
        app = apps.get("notepad")
        if app is None:
            app = NotepadApp()
            apps["notepad"] = app
        app.open_file(path)
        open_app("notepad")

    def draw_home():
        screen.fill(BG)
        # Subtle desktop grid and central welcome panel.
        for x in range(0, WIDTH, 32):
            pygame.draw.line(screen, (31, 39, 53), (x, 0), (x, CONTENT_HEIGHT), 1)
        for y in range(0, CONTENT_HEIGHT, 32):
            pygame.draw.line(screen, (31, 39, 53), (0, y), (WIDTH, y), 1)

        panel = pygame.Rect(48, 65, WIDTH - 96, 170)
        pygame.draw.rect(screen, PANEL, panel, border_radius=14)
        pygame.draw.rect(screen, PANEL_LIGHT, panel, 1, border_radius=14)
        logo = fonts["large"].render("LCDOS", True, ACCENT)
        screen.blit(logo, logo.get_rect(center=(WIDTH // 2, 112)))
        subtitle = fonts["normal"].render("Your Raspberry Pi desktop", True, TEXT)
        screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 145)))
        draw_text(screen, fonts["small"], "Open START to browse applications.", 112, 178, MUTED)
        draw_text(screen, fonts["small"], "Or use the pinned apps on the taskbar.", 115, 198, MUTED)
        draw_text(screen, fonts["small"], status[:68], 12, CONTENT_HEIGHT - 18, MUTED)

    try:
        while running:
            if active_id == "home":
                draw_home()
            else:
                app = apps.get(active_id)
                if app is None:
                    active_id = "home"
                    draw_home()
                else:
                    app.draw(screen, content_area, fonts)

            start_menu.draw(screen, fonts)
            taskbar_buttons = draw_taskbar(screen, fonts, active_id)
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if event.pos[1] >= CONTENT_HEIGHT:
                        if taskbar_buttons["start"].collidepoint(event.pos):
                            start_menu.toggle()
                        else:
                            for app_id, rect in taskbar_buttons.items():
                                if app_id != "start" and rect.collidepoint(event.pos):
                                    open_app(app_id)
                                    break
                        continue

                    if start_menu.open:
                        selected_app = start_menu.handle_click(event.pos, screen)
                        if selected_app:
                            open_app(selected_app)
                        continue

                if event.type == pygame.KEYDOWN and event.key == pygame.K_q:
                    required_modifiers = pygame.KMOD_CTRL | pygame.KMOD_ALT
                    if event.mod & required_modifiers == required_modifiers:
                        running = False
                        break

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    if start_menu.open:
                        start_menu.close()
                    elif active_id != "home":
                        active_id = "home"
                    continue

                if start_menu.open and event.type == pygame.MOUSEBUTTONDOWN:
                    selected_app = start_menu.handle_click(event.pos, screen)
                    if selected_app:
                        open_app(selected_app)
                    continue

                if active_id != "home":
                    app = apps.get(active_id)
                    if app is not None:
                        app.handle_event(event, {
                            "open_app": open_app,
                            "set_status": set_status,
                            "launch_classic": launch_classic,
                        })

            clock.tick(30)
    finally:
        pygame.key.stop_text_input()
        pygame.quit()
