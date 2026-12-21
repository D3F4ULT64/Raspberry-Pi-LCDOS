import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import pygame

sys.path.append(str(Path(__file__).resolve().parent.parent))
from system.display import clear, write, shutdown

APP_NAME = "Network"
APP_VERSION = "1.0"

def get_ip_address():
    connection = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    connection.settimeout(1)
    try:
        connection.connect(("1.1.1.1", 53))
        address = connection.getsockname()[0]
        return address if not address.startswith("127.") else "Offline"
    except OSError:
        return "Offline"
    finally:
        connection.close()

def get_wifi_name():
    if not shutil.which("iwgetid"):
        return "iwgetid missing"
    try:
        result = subprocess.run(["iwgetid", "-r"], capture_output=True, text=True, timeout=2, check=False)
        return result.stdout.strip() or "Not connected"
    except (OSError, subprocess.TimeoutExpired):
        return "Unavailable"

def refresh_network():
    return get_ip_address(), get_wifi_name()

pygame.init()
pygame.display.set_caption("LCD OS Network")
screen = pygame.display.set_mode((460, 190))
clock = pygame.time.Clock()
title_font = pygame.font.SysFont(None, 36)
value_font = pygame.font.SysFont(None, 29)
hint_font = pygame.font.SysFont(None, 22)

ip_address, wifi_name = refresh_network()
last_refresh = time.monotonic()
last_lcd_content = None
running = True
clear()

while running:
    if time.monotonic() - last_refresh >= 15:
        ip_address, wifi_name = refresh_network()
        last_refresh = time.monotonic()

    screen.fill((25, 34, 45))
    screen.blit(title_font.render("Network status", True, (240, 240, 245)), (20, 16))
    screen.blit(value_font.render("IP address", True, (110, 225, 175)), (20, 62))
    screen.blit(value_font.render(ip_address, True, (245, 210, 100)), (175, 62))
    screen.blit(value_font.render("Wi-Fi", True, (110, 225, 175)), (20, 105))
    screen.blit(value_font.render(wifi_name[:22], True, (245, 210, 100)), (175, 105))
    screen.blit(hint_font.render("R = refresh   Esc = exit   Auto refresh: 15s", True, (180, 185, 195)), (20, 158))
    pygame.display.flip()
    lcd_content = (("IP " + ip_address)[:16], ("WiFi " + wifi_name)[:16])
    if lcd_content != last_lcd_content:
        write(*lcd_content)
        last_lcd_content = lcd_content

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_r:
                ip_address, wifi_name = refresh_network()
                last_refresh = time.monotonic()
    clock.tick(10)

shutdown()
pygame.quit()
