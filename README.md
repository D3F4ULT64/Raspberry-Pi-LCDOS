# LCDOS

**LCDOS v3.0 GUI Alpha** is a lightweight desktop environment for Raspberry Pi. It combines a Pygame graphical desktop with a 16×2 I²C character LCD boot display and a collection of classic utilities.

## v3.0 GUI Alpha

The desktop provides five main entry points:

- **Terminal** — run shell commands or switch to the Python console with `/python`. Use `/shell` to return to shell mode and `/help` to see terminal commands. It starts in your home folder and prevents changing into the protected LCDOS installation folder.
- **Notepad** — edit text files and save with `Ctrl+S`. New notes are saved as `~/Documents/Untitled.txt`.
- **Calculator** — basic arithmetic with keyboard input or the on-screen keys. Expressions are evaluated using a restricted arithmetic parser.
- **File Manager** — browse your home folder, open text files in Notepad, and navigate folders. The LCDOS installation directory is hidden and cannot be entered from this view.
- **LCDOS System Centre** — launch the classic LCDOS utilities or check for updates from GitHub. After an update is downloaded, restart LCDOS to load the new version.

The GUI is an alpha release. The Terminal runs user-entered shell commands with the current user's permissions; only run commands you understand.

## Hardware

- Raspberry Pi (project target: Raspberry Pi 5)
- 16×2 character LCD with PCF8574 I²C backpack
- Optional buzzer connected to GPIO 18
- Keyboard and a graphical display for the desktop

**Wiring note:** Raspberry Pi GPIO uses 3.3V logic. Ensure the LCD backpack's SDA/SCL signals are safe for 3.3V GPIO; do not connect 5V I²C pull-ups directly to the Pi's GPIO pins.

## Requirements

- Raspberry Pi OS
- Python 3
- Pygame
- RPLCD
- gpiozero
- Git (for the in-app updater)
- I²C enabled for the character LCD

Install the system packages with:

```bash
sudo apt update
sudo apt install -y python3 python3-pygame python3-rplcd python3-gpiozero git i2c-tools
```

Check the detected I²C address with:

```bash
sudo i2cdetect -y 1
```

The default LCD address is `0x27`. Update `boot.py` if your backpack uses a different address.

## Installation

Clone the project into its standard installation directory:

```bash
git clone https://github.com/D3F4ULT64/Raspberry-Pi-LCDOS.git "$HOME/lcd_os"
chmod +x "$HOME/lcd_os/install.sh"
bash "$HOME/lcd_os/install.sh"
```

The installer prepares system packages and installs the `lcdos` command for launching individual classic utilities.

## Starting LCDOS

Start the GUI desktop with:

```bash
lcdos
```

You can also start it directly with `python3 "$HOME/lcd_os/main.py"`.

When Raspberry Pi OS is configured to start LCDOS automatically, this is the entry point to run for the desktop session. The repository does not silently replace the Raspberry Pi OS boot process; configure your own console or desktop autostart method.

## Updating from inside LCDOS

You do **not** need to open the LCDOS installation folder in the File Manager.

1. Open **LCDOS** on the desktop.
2. Select **Check for Updates** in System Centre.
3. Wait for the result message.
4. Restart LCDOS after an update has been downloaded.

The updater runs Git inside the installation directory internally. It requires the project to have been installed with Git using the clone instructions above and requires network access.

For the **one-time upgrade from an older LCDOS release** that does not yet have System Centre, run this from an available shell or remote SSH session:

```bash
git -C "$HOME/lcd_os" pull --ff-only origin main
sudo ln -sfn "$HOME/lcd_os/lcdos" /usr/local/bin/lcdos
```

This updates the installation in place without changing your current directory and refreshes the `lcdos` command link. Restart LCDOS afterwards. You can also launch the GUI directly with `python3 "$HOME/lcd_os/main.py"`. Once v3.0 is running, use System Centre for future updates.

## Classic utilities

Choose **LCDOS → Classic Apps** to open the existing utilities, including:

- Calculator
- Car
- Clock
- Dice
- System information
- Monitor
- Network status
- Snake
- Stopwatch
- Timer

You can also launch an individual utility from a terminal using the installed command:

```bash
lcdos clock
lcdos monitor
lcdos timer 90
lcdos timer 2:30
lcdos calculator
lcdos dice
lcdos network
lcdos info
```

The timer accepts a number of seconds or a `minutes:seconds` value.

## Project layout

```text
lcd_os/
├── apps/                 # Classic LCDOS utilities
├── boot.py               # 16×2 LCD boot animation
├── classic_launcher.py   # Classic app launcher
├── config.json           # LCDOS configuration
├── desktop.py            # v3.0 GUI desktop and built-in apps
├── install.sh            # Installer
├── lcd/                  # Basic LCD driver wrapper
├── lcdos                 # Command-line classic app launcher
├── main.py               # Main GUI startup
└── system/               # Shared LCD display helpers
```

## Troubleshooting

- **LCD shows blocks or no text:** check power, contrast, I²C enablement, wiring, and the address reported by `i2cdetect`.
- **No buzzer sound:** the buzzer is optional; check GPIO 18 wiring and `boot_sound` in `config.json`.
- **The desktop does not appear:** run `python3 ~/lcd_os/main.py` from a graphical session and check that Pygame is installed.
- **In-app update fails:** verify that LCDOS was installed with `git clone`, that Git is installed, and that the Pi has internet access.
- **Notepad cannot save:** check that your home folder is writable.

## License

MIT. See [LICENSE](LICENSE).
