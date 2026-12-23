# LCDOS

**LCDOS 4.0 Ubuntu Desktop Alpha** is a PySide6 desktop shell designed to run full-screen on top of Ubuntu Linux, including Ubuntu 26.04 LTS on Raspberry Pi 5.

LCDOS is not a Linux distribution and does not replace Ubuntu. Ubuntu remains responsible for the kernel, bootloader, device drivers, firmware, networking, audio, Bluetooth, storage, services, user accounts, permissions and package management. LCDOS is the graphical desktop session running as a normal user application.

## The new Qt desktop

The active redesign uses **PySide6 / Qt 6** instead of the old Pygame desktop. Qt receives normal Linux mouse and keyboard input, draws the pointer using the host graphical session, and manages LCDOS's internal application windows.

- Full-screen desktop window by default, with a windowed mode for testing.
- Top panel with application launcher, clock, host name and session menu.
- Bottom application dock.
- Searchable application launcher.
- Internal movable/resizable application windows.
- Built-in Files, Terminal, Text Editor, Calculator and System Information apps.
- An **embedded Chromium-based web browser**, rendered inside an LCDOS application window using Qt WebEngine. Its cookies and browser cache are stored in the user's LCDOS application data folder.
- Right-click desktop menu.
- `Ctrl+Shift+T` opens Terminal, `Ctrl+Space` opens the launcher, and `Ctrl+Alt+Q` exits LCDOS.

The built-in browser uses Qt WebEngine's Chromium engine; it does not open Ubuntu's separate browser window. Search terms entered in the address bar use Google Search, while web addresses open directly.

The built-in Terminal is currently a shell command runner, not a complete terminal emulator. Programs that need a real TTY, such as `nano`, `top` or interactive SSH, are not supported yet. The File Manager opens common text files inside LCDOS; other file types are handed to Ubuntu's default application. Those external applications appear as normal host windows.

The previous Pygame desktop is still available for comparison:

~~~bash
lcdos --legacy
~~~

## Ubuntu foundation

The intended Raspberry Pi target is **Ubuntu 26.04 LTS for Raspberry Pi 5**. Ubuntu's official Raspberry Pi downloads list Raspberry Pi 5 support. LCDOS is also ordinary Python/Qt software and can run on other supported Ubuntu systems with a graphical session.

For a first test, use the Ubuntu Desktop image on a spare SD card. Do not overwrite a working Raspberry Pi OS card just to try the alpha. Ubuntu Desktop provides a graphical login session for the full-screen LCDOS window. A later slim build can use Ubuntu Server plus a small Wayland compositor, but it must still retain the display/input stack needed to show the Qt window.

LCDOS does not install a new kernel, replace the bootloader, change the default boot target, remove GNOME, disable Ubuntu services or modify system networking. It starts after the Ubuntu user logs in.

## Install

Clone the repository into the standard location:

~~~bash
git clone --branch ubuntu-pyside-desktop --single-branch https://github.com/D3F4ULT64/Raspberry-Pi-LCDOS.git "$HOME/lcd_os"
cd "$HOME/lcd_os"
bash install.sh
~~~

The installer adds application dependencies, creates a project-local Python virtual environment and installs PySide6 plus the Qt WebEngine browser module in that environment. Ubuntu's system Python and apt-managed packages are not overwritten.

Start LCDOS:

~~~bash
lcdos
~~~

Try it in a regular window:

~~~bash
lcdos --windowed
~~~

Optional: start LCDOS automatically after the graphical user logs in:

~~~bash
bash install.sh --autostart
~~~

This creates a per-user desktop autostart entry only. It does not change the bootloader or system boot target. Remove the entry with:

~~~bash
bash install.sh --remove-autostart
~~~

To exit the desktop and return to the Ubuntu session underneath, use the power menu or press **Ctrl+Alt+Q**. Exiting LCDOS does not shut down or reboot the computer.

## Updating the redesign branch

This desktop redesign is being developed on the `ubuntu-pyside-desktop` branch:

~~~bash
git -C "$HOME/lcd_os" pull --ff-only
bash "$HOME/lcd_os/install.sh"
~~~

The clone command above already checks out the redesign branch. On later updates, run `git -C "$HOME/lcd_os" pull --ff-only` followed by the installer.

## Development

Run the tests on Ubuntu or another Linux desktop:

~~~bash
QT_QPA_PLATFORM=offscreen .venv/bin/python -m unittest discover -s tests -v
~~~

The Qt test suite creates real widgets using the Qt offscreen platform plugin. It does not replace testing on physical Raspberry Pi hardware, Wayland or X11.

Project layout:

~~~text
lcd_os/
├── apps/                 # Original LCDOS/Pygame utilities
├── lcdos_gui/            # Previous Pygame desktop (legacy)
├── lcdos_qt/
│   ├── apps/              # Built-in Qt applications
│   │   └── browser.py     # Embedded Chromium-based browser
│   ├── desktop.py         # Qt desktop shell and internal window manager
│   ├── launcher.py        # Searchable application launcher
│   ├── main.py            # Qt application startup
│   └── theme.py           # Qt styling
├── boot.py                # Optional 16x2 I2C LCD boot animation
├── install.sh
├── lcdos                  # Command-line launcher
├── main.py
└── requirements-qt.txt
~~~

## Optional hardware

The original 16×2 I²C LCD and buzzer support remains in `boot.py` for Raspberry Pi projects. It is separate from the Qt desktop and is not required to run LCDOS. A missing LCD or buzzer must not prevent the Ubuntu desktop from starting.

## Safety

The built-in Terminal runs commands with the logged-in user's normal permissions. Only run commands you understand. The installer never runs `apt remove` or `apt purge`, and it does not delete Ubuntu's desktop environment.

## License

MIT. See [LICENSE](LICENSE).
