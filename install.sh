#!/bin/bash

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

sudo chmod +x /usr/local/bin/lcdos

echo ""
echo "Installation Complete!"
echo ""
echo "Run:"
echo ""
echo "lcdos"
