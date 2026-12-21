"""
LCD OS Display System
Version: 2.1 Alpha 1
"""

from RPLCD.i2c import CharLCD
from time import sleep

# --------------------------------------------------
# LCD
# --------------------------------------------------

lcd = CharLCD(
    "PCF8574",
    0x27,
    cols=16,
    rows=2
)

# --------------------------------------------------
# Basic Functions
# --------------------------------------------------

def clear():
    """Clear the LCD."""
    lcd.clear()


def shutdown():
    """Clear the LCD and close its I2C connection."""
    try:
        lcd.close(clear=True)
    except Exception:
        # Keep shutdown best-effort so an LCD communication hiccup does not
        # prevent the Pygame app from exiting.
        try:
            lcd.clear()
        except Exception:
            pass


def write(top="", bottom=""):
    """Write two lines to the LCD."""

    lcd.cursor_pos = (0, 0)
    lcd.write_string(top[:16].ljust(16))

    lcd.cursor_pos = (1, 0)
    lcd.write_string(bottom[:16].ljust(16))


def top(text):
    """Write only the top row."""

    lcd.cursor_pos = (0, 0)
    lcd.write_string(text[:16].ljust(16))


def bottom(text):
    """Write only the bottom row."""

    lcd.cursor_pos = (1, 0)
    lcd.write_string(text[:16].ljust(16))


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def center(text):
    """Return centered LCD text."""

    text = text[:16]
    return text.center(16)


def pause(seconds):
    sleep(seconds)


# --------------------------------------------------
# Animations
# --------------------------------------------------

def slide_in(top_text, bottom_text, delay=0.03):
    """Slide text in from the right."""

    top_text = top_text[:16]
    bottom_text = bottom_text[:16]

    for offset in range(16, -1, -1):

        lcd.cursor_pos = (0, 0)
        lcd.write_string(
            (" " * offset + top_text)[:16].ljust(16)
        )

        lcd.cursor_pos = (1, 0)
        lcd.write_string(
            (" " * offset + bottom_text)[:16].ljust(16)
        )

        sleep(delay)


def slide_out(delay=0.03):
    """Slide current display out to the left."""

    line1 = lcd._content[0]
    line2 = lcd._content[1]

    for offset in range(17):

        lcd.cursor_pos = (0, 0)
        lcd.write_string(
            (line1[offset:] + " " * offset)[:16]
        )

        lcd.cursor_pos = (1, 0)
        lcd.write_string(
            (line2[offset:] + " " * offset)[:16]
        )

        sleep(delay)


# --------------------------------------------------
# Boot Helpers
# --------------------------------------------------

def splash(title, subtitle="", seconds=1):

    clear()
    write(center(title), center(subtitle))
    sleep(seconds)
