# LCD OS

LCD OS is a small Raspberry Pi project built around a 16×2 I²C character LCD. It provides a boot display, a Pygame launcher, and a collection of small utilities and games.

The intended setup starts LCD OS automatically when the Raspberry Pi boots into its console environment, taking over that session. The boot/autostart configuration is system-specific; this repository contains the LCD OS application itself.

## Features
- 16×2 I²C LCD output through a PCF8574 I²C backpack.
- Boot and application launch animations with an optional buzzer.
- Pygame application launcher.
- Included apps: calculator, car, clock, dice, monitor, network status, snake, stopwatch, system info, and timer.
- A command-line app launcher (`lcdos`) for launching individual apps.

## Hardware
- Raspberry Pi (project target: Raspberry Pi 5)
- 16×2 character LCD with PCF8574 I²C backpack
- Optional buzzer connected to GPIO 18
- Optional game controller for Snake

**Wiring note:** Raspberry Pi GPIO uses 3.3V logic. Ensure the LCD backpack's SDA/SCL signals are safe for 3.3V GPIO; do not connect 5V I²C pull-ups directly to the Pi's GPIO pins.

## Requirements
- Raspberry Pi OS
- Python 3
- I²C enabled in Raspberry Pi configuration
- Python packages: `pygame`, `RPLCD`, and `gpiozero`
- I²C LCD address configured as `0x27` by default

Check the detected I²C address with:
```bash
sudo i2cdetect -y 1
```

If your backpack uses a different address, update the LCD initialization in the relevant source files. The current code defaults to `0x27`.

## Installation
Clone the repository into the expected project directory:
```bash
git clone https://github.com/D3F4ULT64/Raspberry-Pi-LCDOS.git ~/lcd_os
cd ~/lcd_os
chmod +x install.sh
./install.sh
```

The installer prepares system packages and installs the `lcdos` command. Review `install.sh` before running it; it uses `sudo` to install system packages and the launcher.

## Starting LCD OS
Start the graphical launcher with:
```bash
cd ~/lcd_os
python3 main.py
```

When your Pi is configured to launch LCD OS from its console boot session, it starts automatically and takes over that console. The exact autostart mechanism depends on your Raspberry Pi OS setup and is not configured by this repository's installer.

To launch an individual app from a terminal:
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

## Included apps

| App | What it does | Controls |
| --- | --- | --- |
| Calculator | Evaluates basic arithmetic (`+`, `-`, `*`, `/`, `%`), parentheses, and decimals without using `eval`. | Type an expression; Enter calculates, Backspace deletes, `C` clears, Esc exits. |
| Dice | Rolls one or two six-sided dice. | `1` or `2` selects the number of dice; Space or Enter rolls. |
| Network | Shows the Pi's local IP address and Wi-Fi name. Wi-Fi name detection uses `iwgetid` when installed. | `R` refreshes; automatic refresh every 15 seconds. |
| System Info | Shows CPU temperature, memory usage, and system uptime. | Space or Left/Right changes the page. |

The launcher automatically lists Python files in `apps/`, so new apps placed there appear in the menu without changing the boot setup. When an app is opened, the launcher releases its Pygame display first and restores it after the app exits. Apps close their LCD connection during normal shutdown.

## Project layout
```text
lcd_os/
├── apps/          # LCD OS apps
├── lcd/           # Basic LCD driver wrapper
├── system/        # Shared LCD display helpers and animations
├── boot.py        # Boot and app animations
├── config.json    # Project configuration values
├── install.sh     # Installer
├── lcdos          # Command-line app launcher
└── main.py        # Pygame launcher
```

## Configuration
The current `config.json` documents the project's default version, LCD dimensions/address, buzzer GPIO, and launcher dimensions. Some modules currently initialize the LCD directly with these defaults, so changing `config.json` alone does not yet reconfigure every module.

## Troubleshooting
- **LCD shows blocks or no text:** check power, contrast, I²C enablement, wiring, and the address reported by `i2cdetect`.
- **I²C device is not detected:** check SDA/SCL connections and the Pi's I²C configuration.
- **Pygame window does not appear:** verify that the session has a working display and that Pygame is installed.
- **Buzzer is not present:** apps should be run without relying on buzzer feedback; check GPIO 18 wiring if you use one.

## License
This project is licensed under the MIT License. See [LICENSE](LICENSE).
