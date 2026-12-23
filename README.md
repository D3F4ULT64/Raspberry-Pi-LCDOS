# LCDOS

**LCDOS 4.1 Raspberry Pi Distro Alpha** is a lightweight Ubuntu-based operating system image for the Raspberry Pi 5. It uses Ubuntu as the Linux foundation and starts the LCDOS PySide6 desktop as the user's graphical session.

This repository now builds a **flashable disk image**. It is not an installer for an already-installed Ubuntu Desktop system.

## What is included

The image is built from Canonical's official **Ubuntu Server preinstalled Raspberry Pi ARM64 image**. The build adds only the pieces needed to run LCDOS as a desktop:

- Ubuntu kernel, Raspberry Pi firmware, bootloader files and Pi 5 hardware support from the official Ubuntu image.
- Ubuntu's normal system services, cloud-init first-boot setup, networking, storage, users, permissions and apt package management.
- A minimal Xorg display server, libinput keyboard/mouse support, Openbox window manager and the Qt runtime.
- LCDOS, installed under `/opt/lcdos` and launched automatically after a user signs in on the local console.

**GNOME and the full Ubuntu Desktop environment are not installed.** The normal Ubuntu Server services and system tools are retained; this project does not remove system packages to make the image smaller.

The boot flow is intentionally simple: Ubuntu starts its normal text login on the Raspberry Pi's display. On the first login, Ubuntu asks you to replace its temporary password. After login, LCDOS starts full-screen automatically. This avoids shipping a shared permanent password or enabling automatic login.

## Download a prebuilt image

1. Open the repository's **Actions** tab.
2. Select **Build LCDOS Raspberry Pi image**.
3. Click **Run workflow** and choose the Ubuntu LTS version.
4. When the run finishes, open it and download the `lcdos-raspi5-...` artifact.
5. Extract nothing: the artifact contains an `.img.xz` disk image. Open Raspberry Pi Imager, choose **Use custom image**, select that file, and write it to a spare microSD card.

The build workflow currently defaults to Ubuntu 24.04.5 LTS, matching the Ubuntu LTS release used for the initial Pi 5 bring-up. It can also build from Ubuntu 26.04.1 LTS when that release is selected. The image is ARM64 and intended for Raspberry Pi 5.

## First boot

1. Insert the flashed card into the Raspberry Pi 5 and connect a screen, keyboard and mouse.
2. Connect Ethernet, or configure Wi-Fi in the image writer's cloud-init customisation options if they are offered for the custom image.
3. Power on and wait for cloud-init to finish creating the first user.
4. At the text login, use the default Ubuntu account (`ubuntu` / `ubuntu`) if you did not customise the cloud-init user settings. Ubuntu requires you to change this temporary password at first login.
5. After signing in, the LCDOS graphical desktop starts automatically.

The image does not contain a fixed LCDOS password and does not enable passwordless automatic login. If the image writer customises the cloud-init username, that account receives LCDOS's login startup configuration too.

Press **Ctrl+Alt+Q** to exit LCDOS and return to the console. To stop automatic startup for your account, run `touch ~/.lcdos-no-autostart` at that console. To re-enable it, run `rm ~/.lcdos-no-autostart`. You can always start the desktop manually with `lcdos`.

## Build the image yourself

The easiest supported build method is GitHub Actions (above). The local builder is intended for an Ubuntu x86-64 machine with root access, QEMU user-mode emulation and binfmt support. It downloads the official Ubuntu image, verifies its SHA256 checksum, mounts the image, installs the minimal LCDOS runtime into the ARM64 root filesystem, and repacks it.

On an Ubuntu x86-64 build machine:

~~~bash
sudo apt update
sudo apt install -y qemu-user-static binfmt-support xz-utils curl e2fsprogs util-linux
sudo update-binfmts --enable qemu-aarch64
sudo ./image/build-image.sh
~~~

By default, the output is:

~~~text
dist/lcdos-24.04.5-raspi5-arm64.img.xz
dist/lcdos-24.04.5-raspi5-arm64.img.xz.sha256
~~~

Choose another supported release with:

~~~bash
sudo UBUNTU_VERSION=26.04.1 ./image/build-image.sh
~~~

The build script verifies the official Ubuntu download before changing it. It does not modify the build host's installed operating system; it only mounts and modifies the image file in its working directory.

## Desktop features

The active desktop uses **PySide6 / Qt 6** instead of the previous Pygame shell.

- Full-screen desktop with a top panel, clock, launcher and bottom application dock.
- Searchable application launcher.
- Movable/resizable internal app windows.
- Files, Terminal, Text Editor, Calculator and System Information apps.
- Desktop right-click menu.
- `Ctrl+Shift+T` opens Terminal, `Ctrl+Space` opens the launcher, and `Ctrl+Alt+Q` exits LCDOS.

The built-in Terminal is currently a shell command runner, not a complete terminal emulator. Programs that require a real TTY (for example, `nano`, `top` or interactive SSH) are not supported inside its window yet. The File Manager opens common text files inside LCDOS; other file types are handed to a suitable system application.

The previous Pygame desktop remains in the source tree for development and comparison. The optional 16x2 I²C LCD and buzzer support is separate from the Qt desktop and is not required to boot the image.

## Development and validation

Run the desktop tests on a Linux machine with Python, PySide6 and Pygame installed:

~~~bash
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v
~~~

The GitHub Actions Python validation checks both the legacy and Qt code. The image-build workflow is separate and is started manually to avoid rebuilding a multi-gigabyte disk image on every code push.

**Hardware status:** the image recipe is automated, but every published alpha image still needs a real Raspberry Pi 5 boot test. In particular, HDMI output, mouse/keyboard input, Wi-Fi and Qt's XCB platform must be checked on physical hardware before calling the image stable.

## Project layout

~~~text
lcd_os/
├── image/
│   └── build-image.sh       # Build a flashable Ubuntu + LCDOS image
├── lcdos_qt/                # Active PySide6 desktop and built-in apps
├── lcdos_gui/               # Previous Pygame desktop
├── apps/                    # Original utility apps
├── tests/
├── .github/workflows/
│   ├── image-build.yml      # Manual Raspberry Pi image build
│   └── python-validation.yml
├── install.sh               # Explains that this branch is image-based
└── lcdos                    # Desktop launcher
~~~

## License

MIT. See [LICENSE](LICENSE).
