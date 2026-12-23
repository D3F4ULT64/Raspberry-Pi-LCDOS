"""A small asynchronous shell-command window.

This is a command runner, not a full terminal emulator: programs requiring a
real TTY (for example nano, top, or interactive SSH) need a PTY integration.
"""

import os
import socket

from PySide6.QtCore import QProcess
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)


class TerminalWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.command = QLineEdit()
        self.command.setPlaceholderText("Enter a shell command…")
        self.prompt = QLabel()
        self.prompt.setStyleSheet("color: #a99dff; font-family: monospace;")

        row = QHBoxLayout()
        row.addWidget(self.prompt)
        row.addWidget(self.command, 1)

        layout = QVBoxLayout(self)
        layout.addWidget(self.output, 1)
        layout.addLayout(row)

        self.process = QProcess(self)
        self.process.setWorkingDirectory(os.path.expanduser("~"))
        self.process.readyReadStandardOutput.connect(self._read_stdout)
        self.process.readyReadStandardError.connect(self._read_stderr)
        self.process.finished.connect(self._finished)
        self.command.returnPressed.connect(self.run_command)
        self._update_prompt()
        self.output.appendPlainText("LCDOS Terminal — commands run as your Ubuntu user.")
        self.output.appendPlainText("This alpha is not a full TTY; interactive terminal programs are not supported.")

    def _update_prompt(self):
        current = self.process.workingDirectory() or os.path.expanduser("~")
        home = os.path.expanduser("~")
        shown = "~" + current[len(home):] if current.startswith(home) else current
        self.prompt.setText(f"{os.environ.get('USER', 'user')}@{socket.gethostname()}:{shown}$")

    def run_command(self):
        command = self.command.text().strip()
        if not command:
            return
        if self.process.state() != QProcess.ProcessState.NotRunning:
            self.output.appendPlainText("A command is still running.")
            return

        self.output.appendPlainText(self.prompt.text() + " " + command)
        self.command.clear()

        # Keep the current directory for subsequent commands.
        if command == "cd":
            target = os.path.expanduser("~")
            self.process.setWorkingDirectory(target)
            self._update_prompt()
            return
        if command.startswith("cd "):
            target = os.path.expandvars(os.path.expanduser(command[3:].strip().strip('"').strip("'")))
            if not os.path.isabs(target):
                target = os.path.join(self.process.workingDirectory(), target)
            if os.path.isdir(target):
                self.process.setWorkingDirectory(os.path.abspath(target))
            else:
                self.output.appendPlainText(f"cd: no such directory: {target}")
            self._update_prompt()
            return

        self.process.start("/bin/bash", ["-lc", command])

    def _read_stdout(self):
        text = bytes(self.process.readAllStandardOutput()).decode(errors="replace")
        if text:
            self.output.appendPlainText(text.rstrip("\n"))

    def _read_stderr(self):
        text = bytes(self.process.readAllStandardError()).decode(errors="replace")
        if text:
            self.output.appendPlainText(text.rstrip("\n"))

    def _finished(self, exit_code, exit_status):
        self._read_stdout()
        self._read_stderr()
        if exit_code:
            self.output.appendPlainText(f"[process exited with code {exit_code}]")
        self._update_prompt()
