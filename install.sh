#!/bin/bash

set -e

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

 echo "========================"
echo " Installing LCD OS..."
echo "========================"

sudo apt update

sudo apt install -y \
python3 \
python3-pip \
python3-pygame \
i2c-tools

pip3 install RPLCD gpiozero

sudo install -m 755 "$SCRIPT_DIR/lcdos" /usr/local/bin/lcdos

echo ""
echo "Installation Complete!"
echo ""
echo "Run:"
echo ""
echo "lcdos"
