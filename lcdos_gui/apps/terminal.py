"""Multiline shell and Python command terminal."""

import queue
import shlex
import subprocess
import sys
import threading
from pathlib import Path

import pygame

from .base import BaseApp
from ..theme import (
    ACCENT, GREEN, MUTED, PANEL_DARK, RED, TEXT, YELLOW,
    draw_button, draw_text, wrap_text,
)

class TerminalApp(BaseApp):
    title = "Terminal"

    def __init__(self):
        self.mode = "shell"
        self.cwd = Path.home()
        self.buffer = ""
        self.cursor = 0
        self.output = [
            ("LCDOS Terminal", ACCENT),
            ("Shell mode. Enter creates a new line.", MUTED),
            ("Ctrl+Enter runs the complete block.", MUTED),
            ("Type /python or /shell to switch modes.", MUTED),
        ]
        self.history = []
        self.history_index = 0
        self.busy = False
        self.results = queue.Queue()
        self.status = "Ready"

    def _append_output(self, text, color=TEXT):
        lines = str(text).replace("\r", "").splitlines()
        if not lines:
            lines = [""]
        for line in lines:
            self.output.append((line, color))
        self.output = self.output[-120:]

    def _insert(self, text):
        self.buffer = self.buffer[:self.cursor] + text + self.buffer[self.cursor:]
        self.cursor += len(text)

    def _submit(self):
        command = self.buffer.rstrip()
        if not command or self.busy:
            return
        self.buffer = ""
        self.cursor = 0

        if command in ("/python", "/shell"):
            self.mode = command[1:]
            self._append_output("Switched to " + self.mode + " mode.", GREEN)
            return
        if command == "/clear":
            self.output.clear()
            return
        if command == "/help":
            self._append_output("Enter: new line | Ctrl+Enter: run block", MUTED)
            self._append_output("/python, /shell, /clear, /help", MUTED)
            self._append_output("Shell blocks support normal Bash multiline syntax.", MUTED)
            return

        if not self.history or self.history[-1] != command:
            self.history.append(command)
            self.history = self.history[-100:]
        self.history_index = len(self.history)

        prompt = ">>> " if self.mode == "python" else "$ "
        for line_number, line in enumerate(command.splitlines() or [""]):
            self._append_output((prompt if line_number == 0 else "... ") + line, ACCENT)

        self.busy = True
        self.status = "Running..."

        def worker():
            output = ""
            new_cwd = str(self.cwd)
            try:
                if self.mode == "python":
                    completed = subprocess.run(
                        [sys.executable, "-u", "-c", command],
                        cwd=str(self.cwd),
                        capture_output=True,
                        text=True,
                        timeout=60,
                    )
                else:
                    marker = "__LCDOS_CWD__="
                    script = (
                        "cd -- " + shlex.quote(str(self.cwd)) + "\n"
                        + command + "\n"
                        + "__lcdos_status=$?\n"
                        + "printf '\\n" + marker + "%s\\n' \"$PWD\"\n"
                        + "exit $__lcdos_status\n"
                    )
                    completed = subprocess.run(
                        ["/bin/bash", "--noprofile", "--norc", "-c", script],
                        cwd=str(self.cwd),
                        capture_output=True,
                        text=True,
                        timeout=60,
                    )
                    combined = completed.stdout + completed.stderr
                    marker_line = next(
                        (line for line in combined.splitlines() if line.startswith(marker)),
                        None,
                    )
                    if marker_line:
                        new_cwd = marker_line[len(marker):].strip()
                        combined = combined.replace(marker_line, "").strip()
                    output = combined
                if self.mode == "python":
                    output = completed.stdout + completed.stderr
                if not output.strip():
                    output = "Process finished (exit code " + str(completed.returncode) + ")."
            except subprocess.TimeoutExpired:
                output = "Command timed out after 60 seconds."
            except Exception as error:
                output = "Terminal error: " + str(error)
            self.results.put((output, new_cwd))

        threading.Thread(target=worker, daemon=True).start()

    def handle_event(self, event, context):
        if event.type == pygame.TEXTINPUT and not self.busy:
            self._insert(event.text)
            return

        if event.type != pygame.KEYDOWN or self.busy:
            return

        if event.key == pygame.K_RETURN:
            if event.mod & pygame.KMOD_CTRL:
                self._submit()
            else:
                self._insert("\n")
        elif event.key == pygame.K_BACKSPACE and self.cursor:
            self.buffer = self.buffer[:self.cursor - 1] + self.buffer[self.cursor:]
            self.cursor -= 1
        elif event.key == pygame.K_DELETE and self.cursor < len(self.buffer):
            self.buffer = self.buffer[:self.cursor] + self.buffer[self.cursor + 1:]
        elif event.key == pygame.K_LEFT:
            self.cursor = max(0, self.cursor - 1)
        elif event.key == pygame.K_RIGHT:
            self.cursor = min(len(self.buffer), self.cursor + 1)
        elif event.key == pygame.K_HOME:
            self.cursor = self.buffer.rfind("\n", 0, self.cursor) + 1
        elif event.key == pygame.K_END:
            line_end = self.buffer.find("\n", self.cursor)
            self.cursor = len(self.buffer) if line_end < 0 else line_end
        elif event.key == pygame.K_UP and self.history:
            self.history_index = max(0, self.history_index - 1)
            self.buffer = self.history[self.history_index]
            self.cursor = len(self.buffer)
        elif event.key == pygame.K_DOWN and self.history:
            self.history_index = min(len(self.history), self.history_index + 1)
            self.buffer = self.history[self.history_index] if self.history_index < len(self.history) else ""
            self.cursor = len(self.buffer)
        elif event.key == pygame.K_l and (event.mod & pygame.KMOD_CTRL):
            self.output.clear()

    def draw(self, surface, area, fonts):
        while True:
            try:
                output, new_cwd = self.results.get_nowait()
            except queue.Empty:
                break
            self.busy = False
            if new_cwd:
                candidate = Path(new_cwd).expanduser()
                if candidate.is_dir():
                    self.cwd = candidate
            self._append_output(output, TEXT)
            self.status = "Ready"

        pygame.draw.rect(surface, PANEL_DARK, area)
        draw_text(surface, fonts["title"], "Terminal", 12, 10, ACCENT)
        mode_label = self.mode.upper() + "  |  " + str(self.cwd)
        if len(mode_label) > 61:
            mode_label = "..." + mode_label[-58:]
        draw_text(surface, fonts["small"], mode_label, 12, 36, GREEN)

        output_rect = pygame.Rect(10, 59, area.width - 20, 135)
        pygame.draw.rect(surface, (11, 15, 22), output_rect, border_radius=6)
        display_lines = []
        for line, color in self.output:
            display_lines.extend((wrapped, color) for wrapped in wrap_text(fonts["mono"], line, output_rect.width - 14))
        visible = display_lines[-7:]
        y = output_rect.y + 7
        for line, color in visible:
            draw_text(surface, fonts["mono"], line, output_rect.x + 7, y, color)
            y += 17

        editor_rect = pygame.Rect(10, 201, area.width - 20, 89)
        pygame.draw.rect(surface, (11, 15, 22), editor_rect, border_radius=6)
        draw_text(surface, fonts["small"], "COMMAND EDITOR — Enter = new line, Ctrl+Enter = run",
                  editor_rect.x + 7, editor_rect.y + 5, MUTED)
        input_lines = self.buffer.split("\n")
        cursor_line = self.buffer[:self.cursor].count("\n")
        cursor_column = len(self.buffer[:self.cursor].rsplit("\n", 1)[-1])
        first_line = max(0, len(input_lines) - 4)
        y = editor_rect.y + 25
        for index in range(first_line, len(input_lines)):
            line = input_lines[index]
            draw_text(surface, fonts["mono"], line[-58:], editor_rect.x + 7, y, TEXT)
            if index == cursor_line and not self.busy:
                cursor_x = editor_rect.x + 7 + fonts["mono"].size(line[:cursor_column][-58:])[0]
                pygame.draw.line(surface, ACCENT, (cursor_x, y), (cursor_x, y + 15), 2)
            y += 16

        footer = self.status if not self.busy else "Running command..."
        draw_text(surface, fonts["small"], footer, 12, area.bottom - 16,
                  YELLOW if self.busy else MUTED)
