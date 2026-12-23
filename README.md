# LCDOS

**LCDOS v3.0 GUI Alpha** is a lightweight Raspberry Pi desktop environment built with Pygame and a 16×2 I²C LCD boot display.

## Desktop

LCDOS now has a bottom taskbar with pinned launchers and a Raspberry Pi OS-inspired **Start** menu. The Start menu groups applications into categories:

- **Accessories:** Terminal, Notepad, Calculator and File Manager.
- **Internet:** Chromium Web Browser.
- **Programming:** Python Terminal, Thonny and Recommended Software.
- **Education:** Thonny and Recommended Software.
- **Games:** Snake, Dice and Car.
- **System Tools:** System Centre, Recommended Software, Classic Apps, Monitor, Network Status and System Information.

The taskbar keeps the main applications one click away and has a permanent **EXIT** button. Select **EXIT** to close LCDOS and return to the Raspberry Pi OS desktop session underneath. You can also choose **Start → System Tools → Exit LCDOS**, press **Ctrl+Alt+Q**, or close the LCDOS window. Press **Esc** to return from an internal app to the LCDOS desktop.

## Applications

- **Terminal:** Shell and Python modes. Press **Enter** to add another line and **Ctrl+Enter** to execute the complete multiline block. Use /python and /shell to switch modes, /clear to clear the output, and /help for a reminder. Shell blocks run with Bash; Python blocks run with the system Python interpreter. Each block has a 60-second limit. This is a multiline command terminal, not yet a full interactive TTY emulator, so full-screen programs such as nano are not supported.
- **Notepad:** Multiline text editor. Ctrl+N creates a note and Ctrl+S saves it. The on-screen New action refuses to discard unsaved changes. New notes are saved to ~/Documents/Untitled.txt.
- **Calculator:** Basic arithmetic through the keyboard or clickable buttons. It uses a restricted arithmetic parser, not Python eval.
- **File Manager:** Browse the user's home folder, navigate directories, open text files in Notepad and open other files with the system default application. The LCDOS installation folder and paths outside the home folder are hidden.
- **Chromium:** Launches the installed system Chromium executable directly. LCDOS does not embed Chromium or replace its interface. If Chromium is missing, use Recommended Software to install it.
- **Recommended Software:** Offers optional installation of Chromium, Thonny, Geany, Git, VLC, Audacity, htop and GParted. Selecting Install uses the system's pkexec authentication prompt. If pkexec is unavailable, the app displays the equivalent apt command.
- **System Centre:** Checks for updates from the configured Git branch. Restart LCDOS after updates so the newly downloaded Python modules are loaded.
- **Exit LCDOS:** Closes the LCDOS desktop cleanly and returns to the graphical session that launched it. It does not shut down or reboot the Raspberry Pi.
- **Classic Apps:** Opens the original LCDOS utilities, including Snake, Dice, Car, Clock, Stopwatch, Timer, Monitor, Network and System Information.

The Terminal and Python console execute commands with the current user's permissions. Only run commands you understand.

## Requirements

- Raspberry Pi OS with a graphical display session
- Python 3
- Pygame
- Git (for in-app updates)
- RPLCD and gpiozero (for the optional I²C boot display and buzzer)
- Optional 16×2 character LCD with PCF8574 I²C backpack

The core GUI needs Pygame. The LCD boot display additionally needs I²C enabled and the RPLCD/gpiozero packages.

Install system dependencies:

~~~bash
sudo apt update
sudo apt install -y python3 python3-pygame python3-rplcd python3-gpiozero git i2c-tools
~~~

Check the LCD address with:

~~~bash
sudo i2cdetect -y 1
~~~

The default LCD address is 0x27. Update boot.py if your backpack uses a different address. Raspberry Pi GPIO uses 3.3V logic; ensure the LCD backpack's SDA/SCL signals are safe for 3.3V GPIO.

## Installation

Clone the project into its standard location:

~~~bash
git clone https://github.com/D3F4ULT64/Raspberry-Pi-LCDOS.git "$HOME/lcd_os"
bash "$HOME/lcd_os/install.sh"
~~~

Start the GUI with:

~~~bash
lcdos
~~~

You can also run python3 "$HOME/lcd_os/main.py".

The repository does not automatically replace the Raspberry Pi OS boot process. Configure your preferred graphical-session autostart method to run lcdos.

## Updating

From inside LCDOS, open **Start → System Tools → System Centre → Check for Updates**, then restart LCDOS.

For the one-time update from an older version that does not include the new System Centre, run this from an existing shell or SSH session:

~~~bash
git -C "$HOME/lcd_os" pull --ff-only origin main
sudo ln -sfn "$HOME/lcd_os/lcdos" /usr/local/bin/lcdos
~~~

This updates the repository in place; it does not require changing the current working directory.

## Project layout

~~~text
lcd_os/
├── apps/                      # Original LCDOS utility programs
├── lcdos_gui/
│   ├── apps/
│   │   ├── base.py             # Shared app interface
│   │   ├── browser.py          # System Chromium launcher
│   │   ├── calculator.py       # Calculator
│   │   ├── classic.py          # Original utilities launcher
│   │   ├── file_manager.py     # Home-folder browser
│   │   ├── notepad.py          # Text editor
│   │   ├── recommended.py      # Software installer
│   │   ├── system.py           # System Centre and updater
│   │   └── terminal.py         # Multiline shell/Python terminal
│   ├── desktop.py              # Main desktop event loop
│   ├── start_menu.py           # Categorized Start menu
│   ├── taskbar.py              # Bottom taskbar
│   └── theme.py                # Shared UI theme and drawing helpers
├── boot.py                     # I²C LCD boot animation
├── config.json
├── desktop.py                  # Compatibility entry point
├── install.sh
├── lcdos                       # Command-line launcher
└── main.py                     # LCDOS startup
~~~

## Troubleshooting

- **Chromium does not open:** install it from Recommended Software, then try again.
- **Software installation cannot request a password:** install policykit-1 or use the displayed sudo apt install command from a separate shell.
- **The GUI does not appear:** start LCDOS from a graphical Raspberry Pi OS session and verify that Pygame is installed.
- **The LCD is blank:** check power, contrast, I²C enablement, wiring and the address shown by i2cdetect.
- **An update fails:** verify that the project was cloned with Git, that the Pi has internet access, and that the working tree has no conflicting local edits.

## License

MIT. See [LICENSE](LICENSE).
