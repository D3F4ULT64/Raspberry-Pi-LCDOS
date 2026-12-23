"""LCDOS startup: PySide6 desktop by default, previous Pygame desktop on request."""

import argparse
import json
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
CONFIG_FILE = PROJECT_DIR / "config.json"


def run_legacy_boot_animation():
    try:
        config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        config = {}

    if not config.get("boot_animation", True):
        return
    try:
        import boot
        try:
            boot.boot_animation(sound=config.get("boot_sound", True))
        finally:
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
    except Exception as error:
        print(f"Legacy LCD boot animation unavailable: {error}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="LCDOS Ubuntu desktop shell")
    parser.add_argument("--legacy", action="store_true", help="start the previous Pygame desktop")
    parser.add_argument("--windowed", action="store_true", help="open LCDOS in a normal resizable window")
    parser.add_argument("--fullscreen", action="store_true", help="open LCDOS full-screen (default)")
    args = parser.parse_args()

    if args.legacy:
        run_legacy_boot_animation()
        from lcdos_gui.desktop import run
        run()
        return 0

    try:
        from lcdos_qt.main import run
        return run(fullscreen=not args.windowed)
    except ImportError as error:
        print(
            "LCDOS needs PySide6. Run 'bash install.sh' from the LCDOS folder. "
            f"Import detail: {error}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
