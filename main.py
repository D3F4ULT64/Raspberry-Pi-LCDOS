"""LCDOS v3 GUI startup."""

import json
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
CONFIG_FILE = PROJECT_DIR / "config.json"


def run_boot_animation():
    try:
        config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        config = {}

    if not config.get("boot_animation", True):
        return

    try:
        import boot
    except Exception as error:
        print(f"LCD boot animation unavailable: {error}", file=sys.stderr)
        return

    try:
        boot.boot_animation(sound=config.get("boot_sound", True))
    except Exception as error:
        print(f"LCD boot animation unavailable: {error}", file=sys.stderr)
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


def main():
    run_boot_animation()
    try:
        from lcdos_gui.desktop import run
        run()
    except Exception as error:
        print(f"LCDOS GUI could not start: {error}", file=sys.stderr)
        raise


if __name__ == "__main__":
    main()
