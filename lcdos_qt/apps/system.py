"""Read-only information about the Ubuntu host."""

import os
import platform
import shutil
import socket

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


def _memory_summary():
    try:
        values = {}
        with open("/proc/meminfo", encoding="utf-8") as stream:
            for line in stream:
                key, value = line.split(":", 1)
                if key in {"MemTotal", "MemAvailable"}:
                    values[key] = int(value.split()[0])
        total = values["MemTotal"] / 1024
        available = values["MemAvailable"] / 1024
        return f"{available:,.0f} MiB available of {total:,.0f} MiB"
    except (OSError, KeyError, ValueError):
        return "Memory information unavailable"


class SystemInfoWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        rows = [
            ("Operating system", platform.platform()),
            ("Kernel", platform.release()),
            ("Architecture", platform.machine()),
            ("Hostname", socket.gethostname()),
            ("Python", platform.python_version()),
            ("Processor", platform.processor() or "Not reported"),
            ("Memory", _memory_summary()),
            ("Home folder", os.path.expanduser("~")),
            ("Disk free at home", self._disk_summary()),
        ]
        layout = QVBoxLayout(self)
        title = QLabel(f"This computer is running {platform.system()}. LCDOS is only the desktop shell.")
        title.setWordWrap(True)
        title.setStyleSheet("font-size: 12pt; font-weight: 600; color: #c8c0ff;")
        layout.addWidget(title)
        for name, value in rows:
            label = QLabel(f"<b>{name}</b><br>{value}")
            label.setWordWrap(True)
            label.setStyleSheet("padding: 7px 3px; border-bottom: 1px solid #34435d;")
            layout.addWidget(label)
        layout.addStretch(1)

    @staticmethod
    def _disk_summary():
        try:
            usage = shutil.disk_usage(os.path.expanduser("~"))
            return f"{usage.free / (1024 ** 3):.1f} GiB free of {usage.total / (1024 ** 3):.1f} GiB"
        except OSError:
            return "Disk information unavailable"
