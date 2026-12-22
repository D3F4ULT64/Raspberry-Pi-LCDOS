"""Launch the system Chromium executable without wrapping its interface."""

import shutil
import subprocess


def launch_chromium():
    executable = shutil.which("chromium") or shutil.which("chromium-browser")
    if not executable:
        return False, "Chromium is not installed. Open Recommended Software to install it."
    try:
        subprocess.Popen([executable], start_new_session=True)
        return True, "Chromium launched."
    except OSError as error:
        return False, "Could not launch Chromium: " + str(error)
