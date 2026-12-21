#!/bin/bash

set -e

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

echo "========================"
echo " Installing LCD OS..."
echo "========================"

sudo apt update

sudo apt install -y \
python3 \
python3-pygame \
python3-rplcd \
python3-gpiozero \
git \
i2c-tools


sudo install -m 755 "$SCRIPT_DIR/lcdos" /usr/local/bin/lcdos

echo ""
echo "Installation Complete!"
echo ""
echo "Run:"
echo ""
echo "lcdos"
