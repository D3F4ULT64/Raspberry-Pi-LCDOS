#!/usr/bin/env bash
# Build a flashable Ubuntu Server + LCDOS image for Raspberry Pi 5.
# The source Ubuntu image is downloaded from Canonical and SHA256-verified.

set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
UBUNTU_VERSION="${UBUNTU_VERSION:-24.04.5}"
OUTPUT_DIR="${OUTPUT_DIR:-$REPO_ROOT/dist}"
WORK_DIR="${WORK_DIR:-$REPO_ROOT/.build/lcdos-$UBUNTU_VERSION}"
ARCHIVE_NAME="ubuntu-$UBUNTU_VERSION-preinstalled-server-arm64+raspi.img.xz"
RELEASE_URL="https://cdimage.ubuntu.com/ubuntu/releases/$UBUNTU_VERSION/release"
ARCHIVE="$WORK_DIR/$ARCHIVE_NAME"
RAW_IMAGE="$WORK_DIR/ubuntu-base.img"
ROOTFS="$WORK_DIR/rootfs"
LOOP_DEVICE=""
MOUNTED=()

die() {
  echo "LCDOS image build: $*" >&2
  exit 1
}

cleanup() {
  set +e
  for ((i=${#MOUNTED[@]} - 1; i >= 0; i--)); do
    mountpoint -q "${MOUNTED[$i]}" && umount -lf "${MOUNTED[$i]}"
  done
  MOUNTED=()
  if [[ -n "$LOOP_DEVICE" ]]; then
    losetup -d "$LOOP_DEVICE" 2>/dev/null || true
    LOOP_DEVICE=""
  fi
}
trap cleanup EXIT

[[ "$UBUNTU_VERSION" =~ ^[0-9]{2}\.[0-9]{2}(\.[0-9]+)?$ ]] || die "Invalid UBUNTU_VERSION: $UBUNTU_VERSION"
[[ "$EUID" -eq 0 ]] || die "Run as root, for example: sudo ./image/build-image.sh"

for command in curl sha256sum xz losetup lsblk mount umount mountpoint chroot tar install; do
  command -v "$command" >/dev/null 2>&1 || die "Required command not found: $command"
done

[[ -x /usr/bin/qemu-aarch64-static ]] || die "Install qemu-user-static first."
[[ -e /proc/sys/fs/binfmt_misc/qemu-aarch64 ]] || die "Enable qemu-aarch64 binfmt first (sudo update-binfmts --enable qemu-aarch64)."

mkdir -p "$WORK_DIR" "$OUTPUT_DIR"
rm -f "$ARCHIVE" "$RAW_IMAGE"
rm -rf "$ROOTFS"
mkdir -p "$ROOTFS"

echo "Downloading official Ubuntu $UBUNTU_VERSION Raspberry Pi Server image..."
curl --fail --location --retry 3 --retry-delay 2 --output "$ARCHIVE" "$RELEASE_URL/$ARCHIVE_NAME"
curl --fail --location --retry 3 --retry-delay 2 --output "$WORK_DIR/SHA256SUMS" "$RELEASE_URL/SHA256SUMS"

EXPECTED_SHA="$(awk -v target="$ARCHIVE_NAME" '$2 == target || $2 == "*" target {print $1; exit}' "$WORK_DIR/SHA256SUMS")"
[[ "$EXPECTED_SHA" =~ ^[[:xdigit:]]{64}$ ]] || die "Could not find the official checksum for $ARCHIVE_NAME"
printf '%s  %s\n' "$EXPECTED_SHA" "$ARCHIVE" | sha256sum --check --status || die "Ubuntu image checksum verification failed."

echo "Decompressing the verified Ubuntu image..."
xz --decompress --stdout "$ARCHIVE" > "$RAW_IMAGE"

echo "Attaching the image and locating its partitions..."
LOOP_DEVICE="$(losetup --find --show --partscan "$RAW_IMAGE")"
udevadm settle || true
ROOT_PARTITION="$(lsblk --raw --paths --noheadings --output NAME,FSTYPE "$LOOP_DEVICE" | awk '$2 == "ext4" {print $1; exit}')"
BOOT_PARTITION="$(lsblk --raw --paths --noheadings --output NAME,FSTYPE "$LOOP_DEVICE" | awk '$2 == "vfat" {print $1; exit}')"
[[ -n "$ROOT_PARTITION" ]] || die "Could not find the Ubuntu ext4 root partition."
[[ -n "$BOOT_PARTITION" ]] || die "Could not find the Raspberry Pi FAT boot partition."

mount "$ROOT_PARTITION" "$ROOTFS"
MOUNTED+=("$ROOTFS")
mkdir -p "$ROOTFS/boot/firmware"
mount "$BOOT_PARTITION" "$ROOTFS/boot/firmware"
MOUNTED+=("$ROOTFS/boot/firmware")

for name in dev proc sys run; do
  mkdir -p "$ROOTFS/$name"
  if [[ "$name" == "dev" ]]; then
    mount --rbind "/$name" "$ROOTFS/$name"
    mount --make-rslave "$ROOTFS/$name"
  else
    mount --bind "/$name" "$ROOTFS/$name"
  fi
  MOUNTED+=("$ROOTFS/$name")
done

cp /usr/bin/qemu-aarch64-static "$ROOTFS/usr/bin/qemu-aarch64-static"

echo "Copying LCDOS source into the Ubuntu image..."
mkdir -p "$ROOTFS/opt/lcdos"
tar -C "$REPO_ROOT" \
  --exclude='.git' \
  --exclude='.github' \
  --exclude='.build' \
  --exclude='dist' \
  --exclude='.venv' \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  -cf - . | tar -C "$ROOTFS/opt/lcdos" -xf -

echo "Installing the small graphical runtime and LCDOS..."
chroot "$ROOTFS" /usr/bin/qemu-aarch64-static /bin/bash -s <<'CHROOT'
set -Eeuo pipefail
export DEBIAN_FRONTEND=noninteractive
export NEEDRESTART_MODE=a

# A chroot must not start services on the build host.
printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d
chmod 0755 /usr/sbin/policy-rc.d

apt-get update
apt-get install -y --no-install-recommends \
  ca-certificates \
  dbus-x11 \
  fonts-dejavu-core \
  git \
  libdbus-1-3 \
  libdrm2 \
  libegl-mesa0 \
  libegl1 \
  libfontconfig1 \
  libfreetype6 \
  libgbm1 \
  libgl1 \
  libgl1-mesa-dri \
  libglib2.0-0 \
  libice6 \
  libsm6 \
  libxcb-cursor0 \
  libxcb-icccm4 \
  libxcb-image0 \
  libxcb-keysyms1 \
  libxcb-randr0 \
  libxcb-render-util0 \
  libxcb-shape0 \
  libxcb-sync1 \
  libxcb-util1 \
  libxcb-xfixes0 \
  libxcb-xinerama0 \
  libxcb-xkb1 \
  libx11-6 \
  libx11-xcb1 \
  libxcursor1 \
  libxext6 \
  libxfixes3 \
  libxi6 \
  libxinerama1 \
  libxkbcommon-x11-0 \
  libxrandr2 \
  libxrender1 \
  openbox \
  python3 \
  python3-pip \
  python3-venv \
  x11-xserver-utils \
  xinit \
  xserver-xorg-core \
  xserver-xorg-input-libinput \
  xdg-utils

rm -f /usr/sbin/policy-rc.d

chmod -R a+rX /opt/lcdos
python3 -m venv --system-site-packages /opt/lcdos/.venv
/opt/lcdos/.venv/bin/python -m pip install --disable-pip-version-check --no-cache-dir --upgrade pip
/opt/lcdos/.venv/bin/python -m pip install --disable-pip-version-check --no-cache-dir -r /opt/lcdos/requirements-qt.txt
/opt/lcdos/.venv/bin/python -c "from PySide6.QtWidgets import QApplication; print('PySide6 import OK')"

# Raspberry Pi 5 exposes its 3D renderer and display controller as separate
# DRM devices. Match the VC4 display controller by driver instead of relying
# on Xorg's automatic GPU ordering.
mkdir -p /etc/X11/xorg.conf.d
cat > /etc/X11/xorg.conf.d/99-vc4.conf <<'XORG'
Section "OutputClass"
    Identifier "vc4"
    MatchDriver "vc4"
    Driver "modesetting"
    Option "PrimaryGPU" "true"
EndSection
XORG

ln -sfn /opt/lcdos/lcdos /usr/local/bin/lcdos
chmod 0755 /opt/lcdos/lcdos

# xinit starts a minimal Openbox session and then the LCDOS desktop.
cat > /etc/skel/.xinitrc <<'XINIT'
#!/bin/sh
unset SESSION_MANAGER
export QT_QPA_PLATFORM=xcb
eval "$(dbus-launch --sh-syntax --exit-with-session)"
openbox-session &
exec /usr/local/bin/lcdos
XINIT
chmod 0755 /etc/skel/.xinitrc

# Start X only after a real user's first local-console login. This lets
# cloud-init's temporary Ubuntu password expire and be changed safely first.
cat > /etc/profile.d/90-lcdos.sh <<'PROFILE'
# Start LCDOS after an interactive login on the Pi's primary console.
if [ -n "${PS1:-}" ] &&
   [ -z "${DISPLAY:-}" ] &&
   [ "$(id -u)" -ge 1000 ] &&
   [ "$(id -u)" -lt 60000 ] &&
   [ "$(tty 2>/dev/null || true)" = "/dev/tty1" ] &&
   [ ! -e "$HOME/.lcdos-no-autostart" ]; then
  if ! startx -- -keeptty; then
    echo "LCDOS could not start. Automatic startup has been disabled for this account."
    touch "$HOME/.lcdos-no-autostart"
  fi
fi
PROFILE
chmod 0644 /etc/profile.d/90-lcdos.sh

# If a home directory already exists in the image, seed its xinit file too.
if [ -d /home ]; then
  for home_dir in /home/*; do
    [ -d "$home_dir" ] || continue
    cp /etc/skel/.xinitrc "$home_dir/.xinitrc"
    chown --reference="$home_dir" "$home_dir/.xinitrc"
  done
fi

# Keep Ubuntu Server's multi-user boot and its original kernel/firmware.
# The graphical session is launched only after a local user login.
systemctl --root=/ set-default multi-user.target || true

rm -f /usr/bin/qemu-aarch64-static
apt-get clean
rm -rf /var/lib/apt/lists/*
CHROOT

sync
cleanup

OUTPUT_FILE="$OUTPUT_DIR/lcdos-$UBUNTU_VERSION-raspi5-arm64.img.xz"
TEMP_OUTPUT="$OUTPUT_FILE.tmp"
echo "Compressing the customised image..."
xz --threads=0 --compress --stdout --check=crc64 --memlimit-compress=70% "$RAW_IMAGE" > "$TEMP_OUTPUT"
mv "$TEMP_OUTPUT" "$OUTPUT_FILE"
sha256sum "$OUTPUT_FILE" > "$OUTPUT_FILE.sha256"

rm -f "$RAW_IMAGE" "$ARCHIVE"
echo
echo "LCDOS image build complete:"
echo "  $OUTPUT_FILE"
echo "  $OUTPUT_FILE.sha256"
