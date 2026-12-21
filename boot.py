from RPLCD.i2c import CharLCD
from gpiozero import Buzzer
from time import sleep

lcd = CharLCD(
    "PCF8574",
    0x27,
    cols=16,
    rows=2
)

buzzer = Buzzer(18)


def beep(length=0.08, enabled=True):
    """Play a short boot beep when sound is enabled and the buzzer is available."""
    if not enabled:
        return

    try:
        buzzer.on()
        sleep(length)
    except Exception:
        # The buzzer is optional; it must never prevent LCD OS from booting.
        pass
    finally:
        try:
            buzzer.off()
        except Exception:
            pass


def boot_animation(sound=True):
    """Show the LCD OS startup animation on the 16x2 character LCD."""
    lcd.clear()

    lcd.write_string("LCD OS")
    lcd.cursor_pos = (1, 0)
    lcd.write_string("Starting...")

    beep(enabled=sound)
    sleep(0.8)

    # ASCII characters are supported by standard character LCDs.
    bars = [
        "#---------",
        "##--------",
        "####------",
        "######----",
        "########--",
        "##########",
    ]

    for bar in bars:
        lcd.clear()
        lcd.write_string("Loading LCD OS")
        lcd.cursor_pos = (1, 0)
        lcd.write_string(f"[{bar}]")
        sleep(0.25)

    lcd.clear()
    lcd.write_string("Welcome!")
    lcd.cursor_pos = (1, 0)
    lcd.write_string("LCD OS v2.1")

    beep(0.06, enabled=sound)
    sleep(0.08)
    beep(0.12, enabled=sound)

    sleep(1)
    lcd.clear()


def app_animation(app):
    """Show a short animation while an LCD OS app is launching."""
    lcd.clear()
    lcd.write_string("Launching...")
    lcd.cursor_pos = (1, 0)
    lcd.write_string(app[:16])

    beep()
    sleep(0.6)
    lcd.clear()
