"""LCDOS v3.0 GUI Alpha desktop environment."""

import ast
import contextlib
import io
import math
import os
import queue
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path

import pygame

VERSION = "3.0 GUI Alpha"
WIDTH = 500
HEIGHT = 350
ROOT_DIR = Path(__file__).resolve().parent
HOME_DIR = Path.home()
APPS_DIR = ROOT_DIR / "apps"

BG = (22, 27, 38)
PANEL = (34, 42, 57)
PANEL_LIGHT = (48, 59, 78)
ACCENT = (70, 170, 255)
TEXT = (235, 240, 248)
MUTED = (155, 169, 190)
GREEN = (95, 205, 145)
RED = (235, 105, 105)


def safe_calculate(expression):
    """Evaluate basic calculator arithmetic without eval()."""
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            value = node.value
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            value = value if isinstance(node.op, ast.UAdd) else -value
        elif isinstance(node, ast.BinOp):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                value = left + right
            elif isinstance(node.op, ast.Sub):
                value = left - right
            elif isinstance(node.op, ast.Mult):
                value = left * right
            elif isinstance(node.op, ast.Div):
                value = left / right
            elif isinstance(node.op, ast.FloorDiv):
                value = left // right
            elif isinstance(node.op, ast.Mod):
                value = left % right
            elif isinstance(node.op, ast.Pow):
                if abs(right) > 10:
                    raise ValueError("Exponent too large")
                value = left ** right
            else:
                raise ValueError("Unsupported operator")
        else:
            raise ValueError("Only basic arithmetic is allowed")

        if isinstance(value, int) and abs(value) > 1e15:
            raise ValueError("Result is too large")
        if isinstance(value, float) and (not math.isfinite(value) or abs(value) > 1e15):
            raise ValueError("Result is too large")
        return value

    return visit(tree)


def draw_text(surface, font, text, x, y, color=TEXT):
    rendered = font.render(str(text), True, color)
    surface.blit(rendered, (x, y))
    return rendered.get_rect(topleft=(x, y))


def draw_button(surface, font, rect, label, selected=False):
    pygame.draw.rect(surface, ACCENT if selected else PANEL_LIGHT, rect, border_radius=8)
    pygame.draw.rect(surface, (80, 100, 128), rect, 1, border_radius=8)
    label_image = font.render(label, True, TEXT)
    surface.blit(label_image, label_image.get_rect(center=rect.center))


def inside_home(path):
    try:
        path.resolve().relative_to(HOME_DIR.resolve())
        return True
    except (OSError, ValueError):
        return False


def run():
    pygame.init()
    pygame.key.start_text_input()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"LCDOS v{VERSION}")
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont(None, 25)
    font = pygame.font.SysFont(None, 20)
    small_font = pygame.font.SysFont(None, 16)
    mono_font = pygame.font.SysFont("dejavusansmono", 16)

    page = "desktop"
    status = "Welcome to LCDOS"
    results = queue.Queue()

    # Terminal state
    terminal_mode = "shell"
    terminal_cwd = HOME_DIR
    terminal_input = ""
    terminal_lines = ["LCDOS Terminal", "Type /help for commands.", ""]
    terminal_history = []
    terminal_history_index = 0
    terminal_busy = False
    python_namespace = {"__name__": "__console__"}

    # Notepad state
    note_text = ""
    note_path = None
    note_status = "Ctrl+S to save"
    note_cursor = 0
    note_dirty = False

    # Calculator state
    calc_input = ""
    calc_result = ""

    # File manager state. The LCDOS installation folder is intentionally hidden.
    file_dir = HOME_DIR
    file_entries = []
    file_scroll = 0
    selected_file = 0

    # Classic apps state
    classic_apps = []
    classic_selected = 0
    update_busy = False
    system_status = "LCDOS is running."

    def add_terminal(text):
        for line in str(text).replace("\r", "").splitlines():
            terminal_lines.append(line)
        if not str(text).splitlines():
            terminal_lines.append("")
        del terminal_lines[:-100]

    def refresh_files():
        nonlocal file_entries, selected_file, file_scroll
        entries = []
        try:
            for item in file_dir.iterdir():
                if item.name.startswith("."):
                    continue
                try:
                    resolved = item.resolve()
                except OSError:
                    continue
                system_root = ROOT_DIR.resolve()
                if resolved == system_root or system_root in resolved.parents:
                    continue
                if item.is_dir():
                    entries.append(item)
                else:
                    entries.append(item)
        except OSError as error:
            status = f"Cannot read folder: {error}"
        else:
            status = ""
        entries.sort(key=lambda item: (not item.is_dir(), item.name.lower()))
        file_entries = entries
        selected_file = min(selected_file, max(0, len(file_entries) - 1))
        file_scroll = 0
        return status

    def open_note(path):
        nonlocal note_text, note_path, note_cursor, note_status, note_dirty, page
        try:
            if path.stat().st_size > 200_000:
                raise ValueError("File is too large for Notepad (200 KB limit)")
            note_text = path.read_text(encoding="utf-8")
            note_path = path
            note_cursor = len(note_text)
            note_dirty = False
            note_status = f"Opened {path.name}"
            page = "notepad"
        except (OSError, UnicodeError, ValueError) as error:
            note_status = f"Could not open: {error}"
            page = "notepad"

    def save_note():
        nonlocal note_path, note_status, note_dirty
        try:
            if note_path is None:
                documents = HOME_DIR / "Documents"
                documents.mkdir(parents=True, exist_ok=True)
                note_path = documents / "Untitled.txt"
            if not inside_home(note_path):
                raise PermissionError("Notepad can only save in your home folder")
            note_path.parent.mkdir(parents=True, exist_ok=True)
            note_path.write_text(note_text, encoding="utf-8")
            note_dirty = False
            note_status = f"Saved: {note_path.name}"
        except OSError as error:
            note_status = f"Save failed: {error}"

    def execute_terminal(command):
        nonlocal terminal_busy, terminal_cwd, terminal_mode, terminal_history_index
        command = command.strip()
        if not command:
            return
        if not terminal_history or terminal_history[-1] != command:
            terminal_history.append(command)
            del terminal_history[:-100]
        terminal_history_index = len(terminal_history)
        add_terminal(f"{'>>> ' if terminal_mode == 'python' else '$ '}{command}")

        if command == "/help":
            add_terminal("/python  switch to Python mode")
            add_terminal("/shell   switch to Shell mode")
            add_terminal("/clear   clear terminal")
            add_terminal("Shell starts in your home folder.")
            return
        if command == "/clear":
            terminal_lines.clear()
            return
        if command == "/python":
            terminal_mode = "python"
            add_terminal("Python mode. Enter one statement or expression per line.")
            return
        if command == "/shell":
            terminal_mode = "shell"
            add_terminal("Shell mode.")
            return

        if terminal_mode == "python":
            terminal_busy = True

            def python_worker():
                output = io.StringIO()
                try:
                    try:
                        parsed = ast.parse(command, mode="eval")
                    except SyntaxError:
                        parsed = None
                    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                        if parsed is not None:
                            value = eval(compile(parsed, "<lcdos-python>", "eval"), python_namespace)
                            if value is not None:
                                print(repr(value))
                        else:
                            exec(compile(command, "<lcdos-python>", "exec"), python_namespace)
                except Exception as error:
                    print(f"{type(error).__name__}: {error}", file=output)
                result = output.getvalue().strip() or "Command finished."
                results.put(("terminal", result[-12000:]))

            threading.Thread(target=python_worker, daemon=True).start()
            return

        # Keep cd changes between commands, while hiding the OS directory from the
        # graphical File Manager. The terminal remains a real user shell.
        if command == "cd" or command.startswith("cd "):
            target_text = command[2:].strip().strip('"').strip("'")
            target = (terminal_cwd / target_text).expanduser() if target_text else HOME_DIR
            try:
                target = target.resolve()
                system_dir = ROOT_DIR.resolve()
                if target == system_dir or system_dir in target.parents:
                    raise PermissionError("LCDOS system folder is managed by the OS. Use LCDOS > Check for Updates.")
                if not target.is_dir():
                    raise NotADirectoryError(str(target))
                terminal_cwd = target
                add_terminal(str(terminal_cwd))
            except OSError as error:
                add_terminal(f"cd: {error}")
            return

        terminal_busy = True

        def worker():
            try:
                completed = subprocess.run(
                    command,
                    shell=True,
                    executable="/bin/bash",
                    cwd=str(terminal_cwd),
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
                output = completed.stdout
                if completed.stderr:
                    output += completed.stderr
                if not output.strip():
                    output = f"Process exited with code {completed.returncode}"
                results.put(("terminal", output[-12000:]))
            except subprocess.TimeoutExpired:
                results.put(("terminal", "Command timed out after 20 seconds."))
            except Exception as error:
                results.put(("terminal", f"Terminal error: {error}"))

        threading.Thread(target=worker, daemon=True).start()

    def start_update():
        nonlocal update_busy, system_status
        if update_busy:
            return
        update_busy = True
        system_status = "Checking GitHub for updates..."

        def worker():
            try:
                completed = subprocess.run(
                    ["git", "pull", "--ff-only", "origin", "main"],
                    cwd=str(ROOT_DIR),
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                output = (completed.stdout + completed.stderr).strip()
                if completed.returncode == 0:
                    if "Already up to date" in output:
                        message = "LCDOS is already up to date."
                    else:
                        message = "Update downloaded. Restart LCDOS to finish."
                    results.put(("update", message))
                else:
                    results.put(("update", "Update failed: " + (output or "Git returned an error")[-400:]))
            except Exception as error:
                results.put(("update", f"Update failed: {error}"))

        threading.Thread(target=worker, daemon=True).start()

    def launch_classic_app(path):
        nonlocal screen, clock, status
        pygame.display.quit()
        pygame.quit()
        try:
            completed = subprocess.run([sys.executable, str(path)], cwd=str(ROOT_DIR), check=False)
            status = f"{path.stem} exited ({completed.returncode})"
        except OSError as error:
            status = f"Could not launch app: {error}"
        pygame.init()
        pygame.key.start_text_input()
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(f"LCDOS v{VERSION}")
        clock = pygame.time.Clock()

    def header(title):
        screen.fill(BG)
        pygame.draw.rect(screen, PANEL, (0, 0, WIDTH, 38))
        draw_text(screen, title_font, title, 13, 9)
        draw_text(screen, small_font, datetime.now().strftime("%H:%M"), WIDTH - 132, 12, MUTED)
        home_rect = pygame.Rect(WIDTH - 66, 7, 58, 24)
        pygame.draw.rect(screen, PANEL_LIGHT, home_rect, border_radius=6)
        home_label = small_font.render("HOME", True, TEXT)
        screen.blit(home_label, home_label.get_rect(center=home_rect.center))

    def draw_desktop():
        screen.fill(BG)
        pygame.draw.rect(screen, PANEL, (0, 0, WIDTH, 38))
        draw_text(screen, title_font, "LCDOS", 14, 9, ACCENT)
        draw_text(screen, small_font, "v3.0 GUI Alpha", 83, 13, MUTED)
        draw_text(screen, small_font, datetime.now().strftime("%a %d %b  %H:%M"), 345, 13, MUTED)

        cards = [
            (pygame.Rect(24, 62, 138, 82), "TERMINAL", "Python + Shell", "terminal"),
            (pygame.Rect(181, 62, 138, 82), "NOTEPAD", "Text editor", "notepad"),
            (pygame.Rect(338, 62, 138, 82), "CALCULATOR", "Math tools", "calculator"),
            (pygame.Rect(102, 165, 138, 82), "FILE MANAGER", "Browse home", "files"),
            (pygame.Rect(259, 165, 138, 82), "LCDOS", "System centre", "system"),
        ]
        for rect, name, detail, _ in cards:
            pygame.draw.rect(screen, PANEL, rect, border_radius=10)
            pygame.draw.rect(screen, PANEL_LIGHT, rect, 1, border_radius=10)
            draw_text(screen, title_font, name, rect.x + 10, rect.y + 18, ACCENT)
            draw_text(screen, small_font, detail, rect.x + 10, rect.y + 48, MUTED)
        pygame.draw.rect(screen, PANEL, (0, HEIGHT - 30, WIDTH, 30))
        draw_text(screen, small_font, "1-5: Open apps     ESC: Exit", 12, HEIGHT - 21, MUTED)
        return cards

    def draw_terminal():
        header("Terminal")
        pygame.draw.rect(screen, (12, 16, 23), (10, 49, 480, 254), border_radius=7)
        mode_label = f"MODE: {terminal_mode.upper()}  |  {terminal_cwd.name or '/'}"
        draw_text(screen, small_font, mode_label, 19, 56, GREEN)
        visible = terminal_lines[-11:]
        y = 79
        for line in visible:
            for start in range(0, max(1, len(line)), 57):
                draw_text(screen, mono_font, line[start:start + 57], 18, y, TEXT)
                y += 17
                if y > 265:
                    break
            if y > 265:
                break
        prompt = ">>> " if terminal_mode == "python" else "$ "
        prompt_color = MUTED if terminal_busy else GREEN
        draw_text(screen, mono_font, prompt + terminal_input[-46:], 18, 281, prompt_color)
        if terminal_busy:
            draw_text(screen, small_font, "Running command...", 340, 307, ACCENT)
        else:
            draw_text(screen, small_font, "Enter: run   /python   /shell   /help", 18, 307, MUTED)

    def draw_notepad():
        header("Notepad")
        name = note_path.name if note_path else "Untitled.txt"
        draw_text(screen, small_font, name + (" *" if note_dirty else ""), 12, 45, ACCENT)
        draw_button(screen, small_font, pygame.Rect(342, 42, 66, 22), "NEW")
        draw_button(screen, small_font, pygame.Rect(414, 42, 68, 22), "SAVE")
        pygame.draw.rect(screen, (12, 16, 23), (9, 70, 482, 239), border_radius=6)
        lines = note_text.split("\n")
        line_index = note_text[:note_cursor].count("\n")
        col_index = len(note_text[:note_cursor].rsplit("\n", 1)[-1])
        first_line = max(0, line_index - 12)
        y = 72
        for index in range(first_line, min(len(lines), first_line + 13)):
            draw_text(screen, small_font, f"{index + 1:02}", 15, y, MUTED)
            line = lines[index]
            draw_text(screen, mono_font, line[:52], 43, y, TEXT)
            if index == line_index:
                caret_x = 43 + mono_font.size(line[:col_index])[0]
                pygame.draw.line(screen, ACCENT, (caret_x, y), (caret_x, y + 15), 1)
            y += 17
        draw_text(screen, small_font, note_status[:55] + "  |  Ctrl+S saves, Ctrl+N new", 12, 318, GREEN)

    def draw_calculator():
        header("Calculator")
        pygame.draw.rect(screen, (12, 16, 23), (18, 54, 464, 48), border_radius=7)
        draw_text(screen, mono_font, calc_input[-42:] or "0", 29, 67, TEXT)
        draw_text(screen, small_font, calc_result[:50], 22, 108, GREEN)
        keys = [
            ["7", "8", "9", "/"],
            ["4", "5", "6", "*"],
            ["1", "2", "3", "-"],
            ["C", "0", ".", "+"],
            ["(", ")", "DEL", "="],
        ]
        for row, values in enumerate(keys):
            for col, label in enumerate(values):
                rect = pygame.Rect(20 + col * 116, 132 + row * 39, 104, 32)
                draw_button(screen, font, rect, label, label == "=")

    def draw_files():
        header("File Manager")
        path_label = str(file_dir)
        if len(path_label) > 55:
            path_label = "..." + path_label[-52:]
        draw_text(screen, small_font, path_label, 12, 45, ACCENT)
        draw_button(screen, small_font, pygame.Rect(420, 42, 68, 22), "UP")
        pygame.draw.rect(screen, (12, 16, 23), (10, 70, 480, 240), border_radius=6)
        y = 77
        for index, item in enumerate(file_entries[file_scroll:file_scroll + 12], start=file_scroll):
            selected = index == selected_file
            color = ACCENT if selected else TEXT
            prefix = "[DIR] " if item.is_dir() else "      "
            draw_text(screen, small_font, prefix + item.name[:48], 19, y, color)
            y += 18
        draw_text(screen, small_font, "Select item and press ENTER. Backspace = parent folder.", 12, 319, MUTED)

    def draw_system():
        header("LCDOS System Centre")
        draw_text(screen, title_font, "LCDOS v3.0 GUI Alpha", 22, 58, ACCENT)
        draw_text(screen, small_font, "A lightweight desktop for Raspberry Pi.", 22, 86, MUTED)
        draw_button(screen, font, pygame.Rect(22, 122, 215, 45), "Classic Apps")
        draw_button(screen, font, pygame.Rect(258, 122, 220, 45), "Check for Updates")
        draw_text(screen, small_font, "Classic Apps opens your existing LCDOS utilities.", 22, 184, MUTED)
        draw_text(screen, small_font, system_status[:65], 22, 220, GREEN if not update_busy else ACCENT)
        draw_text(screen, small_font, "The OS installation folder is managed internally.", 22, 270, MUTED)
        draw_text(screen, small_font, "Use HOME to return to the desktop.", 22, 291, MUTED)

    def draw_classic():
        header("Classic LCDOS Apps")
        if not classic_apps:
            draw_text(screen, font, "No apps found in the apps folder.", 20, 65, MUTED)
        y = 60
        for index, app in enumerate(classic_apps[:12]):
            selected = index == classic_selected
            draw_text(screen, font, ("> " if selected else "  ") + app, 24, y,
                      ACCENT if selected else TEXT)
            y += 23
        draw_text(screen, small_font, "UP/DOWN to select  |  ENTER to launch  |  ESC to return", 12, 320, MUTED)

    def open_file_manager_item():
        nonlocal page, file_dir, status
        if not file_entries:
            return
        item = file_entries[selected_file]
        if item.is_dir():
            if inside_home(item):
                file_dir = item.resolve()
                status = refresh_files()
        else:
            open_note(item)

    running = True
    refresh_files()

    try:
        while running:
            # Collect background terminal and updater results.
            while True:
                try:
                    kind, message = results.get_nowait()
                except queue.Empty:
                    break
                if kind == "terminal":
                    terminal_busy = False
                    add_terminal(message)
                elif kind == "update":
                    update_busy = False
                    system_status = message

            cards = None
            if page == "desktop":
                cards = draw_desktop()
            elif page == "terminal":
                draw_terminal()
            elif page == "notepad":
                draw_notepad()
            elif page == "calculator":
                draw_calculator()
            elif page == "files":
                draw_files()
            elif page == "system":
                draw_system()
            elif page == "classic":
                draw_classic()

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    x, y = event.pos
                    if page == "desktop" and cards:
                        for rect, _name, _detail, target in cards:
                            if rect.collidepoint(event.pos):
                                page = target
                                if page == "files":
                                    status = refresh_files()
                                break
                    elif page != "desktop" and pygame.Rect(WIDTH - 66, 7, 58, 24).collidepoint(event.pos):
                        page = "desktop"
                    elif page == "notepad":
                        if pygame.Rect(342, 42, 66, 22).collidepoint(event.pos):
                            if note_dirty:
                                note_status = "Save this note first (Ctrl+S)."
                            else:
                                note_text = ""
                                note_path = None
                                note_cursor = 0
                                note_status = "New note"
                        elif pygame.Rect(414, 42, 68, 22).collidepoint(event.pos):
                            save_note()
                    elif page == "files":
                        if pygame.Rect(420, 42, 68, 22).collidepoint(event.pos):
                            parent = file_dir.parent
                            if file_dir != HOME_DIR and inside_home(parent):
                                file_dir = parent
                                status = refresh_files()
                        elif 70 <= y < 306:
                            index = file_scroll + (y - 77) // 18
                            if y >= 77 and 0 <= index < min(len(file_entries), file_scroll + 12):
                                selected_file = index
                                open_file_manager_item()
                    elif page == "calculator":
                        keys = [
                            ["7", "8", "9", "/"],
                            ["4", "5", "6", "*"],
                            ["1", "2", "3", "-"],
                            ["C", "0", ".", "+"],
                            ["(", ")", "DEL", "="],
                        ]
                        for row, values in enumerate(keys):
                            for col, label in enumerate(values):
                                rect = pygame.Rect(20 + col * 116, 132 + row * 39, 104, 32)
                                if rect.collidepoint(event.pos):
                                    if label == "C":
                                        calc_input, calc_result = "", ""
                                    elif label == "DEL":
                                        calc_input = calc_input[:-1]
                                    elif label == "=":
                                        try:
                                            calc_result = str(safe_calculate(calc_input))
                                            calc_input = calc_result
                                        except Exception as error:
                                            calc_result = f"Error: {error}"
                                    else:
                                        calc_input += label
                    elif page == "system":
                        if pygame.Rect(22, 122, 215, 45).collidepoint(event.pos):
                            classic_apps = sorted(path.stem for path in APPS_DIR.glob("*.py")
                                                  if path.is_file() and not path.stem.startswith("_"))
                            classic_selected = 0
                            page = "classic"
                        elif pygame.Rect(258, 122, 220, 45).collidepoint(event.pos):
                            start_update()

                if event.type == pygame.MOUSEWHEEL:
                    if page == "files":
                        file_scroll = max(0, min(max(0, len(file_entries) - 12), file_scroll - event.y))
                    elif page == "classic":
                        classic_selected = max(0, min(max(0, len(classic_apps) - 1), classic_selected - event.y))

                if event.type == pygame.TEXTINPUT:
                    if page == "terminal" and not terminal_busy:
                        terminal_input += event.text
                    elif page == "notepad":
                        note_text = note_text[:note_cursor] + event.text + note_text[note_cursor:]
                        note_cursor += len(event.text)
                        note_dirty = True
                    elif page == "calculator":
                        if all(character in "0123456789.+-*/()% " for character in event.text):
                            calc_input += event.text

                if event.type == pygame.KEYDOWN:
                    if page == "desktop":
                        if event.key == pygame.K_ESCAPE:
                            running = False
                        elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                            targets = {
                                pygame.K_1: "terminal",
                                pygame.K_2: "notepad",
                                pygame.K_3: "calculator",
                                pygame.K_4: "files",
                                pygame.K_5: "system",
                            }
                            page = targets[event.key]
                            if page == "files":
                                status = refresh_files()
                    elif event.key == pygame.K_ESCAPE:
                        page = "desktop"
                    elif page == "terminal":
                        if event.key == pygame.K_RETURN and not terminal_busy:
                            command = terminal_input
                            terminal_input = ""
                            execute_terminal(command)
                        elif event.key == pygame.K_BACKSPACE and not terminal_busy:
                            terminal_input = terminal_input[:-1]
                        elif event.key == pygame.K_UP and terminal_history:
                            terminal_history_index = max(0, terminal_history_index - 1)
                            terminal_input = terminal_history[terminal_history_index]
                        elif event.key == pygame.K_DOWN and terminal_history:
                            terminal_history_index = min(len(terminal_history), terminal_history_index + 1)
                            terminal_input = (
                                terminal_history[terminal_history_index]
                                if terminal_history_index < len(terminal_history)
                                else ""
                            )
                    elif page == "notepad":
                        if event.key == pygame.K_s and (event.mod & pygame.KMOD_CTRL):
                            save_note()
                        elif event.key == pygame.K_n and (event.mod & pygame.KMOD_CTRL):
                            if note_dirty:
                                note_status = "Save this note first (Ctrl+S)."
                            else:
                                note_text = ""
                                note_path = None
                                note_cursor = 0
                                note_status = "New note"
                        elif event.key == pygame.K_BACKSPACE and note_cursor > 0:
                            note_text = note_text[:note_cursor - 1] + note_text[note_cursor:]
                            note_cursor -= 1
                            note_dirty = True
                        elif event.key == pygame.K_DELETE and note_cursor < len(note_text):
                            note_text = note_text[:note_cursor] + note_text[note_cursor + 1:]
                            note_dirty = True
                        elif event.key == pygame.K_RETURN:
                            note_text = note_text[:note_cursor] + "\n" + note_text[note_cursor:]
                            note_cursor += 1
                            note_dirty = True
                        elif event.key == pygame.K_LEFT:
                            note_cursor = max(0, note_cursor - 1)
                        elif event.key == pygame.K_RIGHT:
                            note_cursor = min(len(note_text), note_cursor + 1)
                        elif event.key == pygame.K_UP or event.key == pygame.K_DOWN:
                            lines_before = note_text[:note_cursor].split("\n")
                            line = len(lines_before) - 1
                            column = len(lines_before[-1])
                            all_lines = note_text.split("\n")
                            target_line = max(0, line - 1) if event.key == pygame.K_UP else min(len(all_lines) - 1, line + 1)
                            target_column = min(column, len(all_lines[target_line]))
                            note_cursor = sum(len(value) + 1 for value in all_lines[:target_line]) + target_column
                        elif event.key == pygame.K_HOME:
                            note_cursor = note_text.rfind("\n", 0, note_cursor) + 1
                        elif event.key == pygame.K_END:
                            line_end = note_text.find("\n", note_cursor)
                            note_cursor = len(note_text) if line_end == -1 else line_end
                    elif page == "calculator":
                        if event.key == pygame.K_RETURN:
                            try:
                                calc_result = str(safe_calculate(calc_input))
                                calc_input = calc_result
                            except Exception as error:
                                calc_result = f"Error: {error}"
                        elif event.key == pygame.K_BACKSPACE:
                            calc_input = calc_input[:-1]
                    elif page == "files":
                        if event.key == pygame.K_UP and file_entries:
                            selected_file = max(0, selected_file - 1)
                            if selected_file < file_scroll:
                                file_scroll = selected_file
                        elif event.key == pygame.K_DOWN and file_entries:
                            selected_file = min(len(file_entries) - 1, selected_file + 1)
                            if selected_file >= file_scroll + 12:
                                file_scroll = selected_file - 11
                        elif event.key == pygame.K_RETURN:
                            open_file_manager_item()
                        elif event.key == pygame.K_BACKSPACE:
                            parent = file_dir.parent
                            if file_dir != HOME_DIR and inside_home(parent):
                                file_dir = parent
                                status = refresh_files()
                    elif page == "classic":
                        if event.key == pygame.K_UP and classic_apps:
                            classic_selected = max(0, classic_selected - 1)
                        elif event.key == pygame.K_DOWN and classic_apps:
                            classic_selected = min(len(classic_apps) - 1, classic_selected + 1)
                        elif event.key == pygame.K_RETURN and classic_apps:
                            launch_classic_app(APPS_DIR / (classic_apps[classic_selected] + ".py"))
                        elif event.key == pygame.K_ESCAPE:
                            page = "system"

            clock.tick(30)
    finally:
        pygame.quit()


if __name__ == "__main__":
    run()
