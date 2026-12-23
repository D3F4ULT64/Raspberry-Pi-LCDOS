#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"
AUTOSTART_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"
AUTOSTART_FILE="$AUTOSTART_DIR/lcdos.desktop"

case "${1:-}" in
  --remove-autostart)
    rm -f "$AUTOSTART_FILE"
    echo "LCDOS autostart entry removed for this user."
    exit 0
    ;;
  ""|--autostart)
    ;;
  *)
    echo "Usage: $0 [--autostart|--remove-autostart]" >&2
    exit 2
    ;;
esac

if [[ ! -r /etc/os-release ]]; then
  echo "Cannot identify this operating system; refusing to install." >&2
  exit 1
fi
. /etc/os-release
if [[ "${ID:-}" != "ubuntu" ]]; then
  echo "This LCDOS branch targets Ubuntu, not ${PRETTY_NAME:-this operating system}." >&2
  echo "No packages or system settings have been changed." >&2
  exit 1
fi
if ! command -v apt-get >/dev/null 2>&1; then
  echo "LCDOS's Ubuntu installer requires apt-get." >&2
  exit 1
fi

echo "Installing LCDOS application dependencies."
echo "This does not replace Ubuntu, remove GNOME, or change the boot process."

sudo apt-get update
sudo apt-get install -y \
  python3 \
  python3-venv \
  python3-pip \
  git \
  libgl1 \
  libegl1 \
  libxkbcommon-x11-0 \
  libxcb-cursor0 \
  libnss3 \
  libxcomposite1 \
  libxdamage1 \
  libxrandr2 \
  libgbm1 \
  libsnappy1v5 \
  libminizip1t64

if [[ ! -x "$VENV_DIR/bin/python" ]]; then
  python3 -m venv --system-site-packages "$VENV_DIR"
fi

"$VENV_DIR/bin/python" -m pip install --upgrade pip
"$VENV_DIR/bin/python" -m pip install -r "$SCRIPT_DIR/requirements-qt.txt"

# Optional compatibility packages for the previous Pygame desktop and Pi LCD.
if ! sudo apt-get install -y python3-pygame python3-rplcd python3-gpiozero i2c-tools; then
  echo "Optional legacy Pygame/I2C packages were not all available; the Qt desktop is still installed."
fi

sudo ln -sfn "$SCRIPT_DIR/lcdos" /usr/local/bin/lcdos

if [[ "${1:-}" == "--autostart" ]]; then
  mkdir -p "$AUTOSTART_DIR"
  cat > "$AUTOSTART_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=LCDOS
Comment=Start the LCDOS desktop shell
Exec=$SCRIPT_DIR/lcdos --fullscreen
Terminal=false
X-GNOME-Autostart-enabled=true
X-GNOME-Autostart-Delay=3
EOF
  echo "LCDOS will start after this user logs into the graphical desktop."
fi

echo
echo "Installation complete."
echo "Run 'lcdos --windowed' to test, or 'lcdos' for full-screen mode."
