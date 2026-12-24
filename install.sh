#!/usr/bin/env bash
set -euo pipefail

cat <<'MESSAGE'
This branch builds a complete, flashable LCDOS image for Raspberry Pi 5.
It is not an installer for an existing Ubuntu Desktop installation.

To build locally:
  sudo ./image/build-image.sh

Or use GitHub Actions:
  Actions -> Build LCDOS Raspberry Pi image -> Run workflow

The generated .img.xz file is written to dist/.
Flash that image to a spare microSD card with Raspberry Pi Imager's
"Use custom image" option. Do not run this script with sudo on your
normal operating-system installation.
MESSAGE
