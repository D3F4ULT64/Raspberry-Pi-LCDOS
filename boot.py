from RPLCD.i2c import CharLCD
from gpiozero import Buzzer
from time import sleep

lcd = CharLCD(
    'PCF8574',
    0x27,
    cols=16,
    rows=2
)

buzzer = Buzzer(18)


def beep(length=0.08):
    buzzer.on()
    sleep(length)
    buzzer.off()


def boot_animation():

    lcd.clear()

    # -----------------------
    # Frame 1
    # -----------------------

    lcd.write_string("LCD OS")
    lcd.cursor_pos = (1, 0)
    lcd.write_string("Starting...")

    beep()
    sleep(0.8)

    # -----------------------
    # Loading Bar
    # -----------------------

    bars = [
        "█░░░░░░░░░",
        "██░░░░░░░░",
        "████░░░░░░",
        "██████░░░░",
        "████████░░",
        "██████████"
    ]

    for bar in bars:

        lcd.clear()

        lcd.write_string("Loading...")

        lcd.cursor_pos = (1, 0)
        lcd.write_string(bar)

        sleep(0.25)

    # -----------------------
    # Welcome
    # -----------------------

    lcd.clear()

    lcd.write_string("Welcome!")

    lcd.cursor_pos = (1, 0)
    lcd.write_string("LCD OS v1.0")

    beep(0.06)
    sleep(0.08)
    beep(0.12)

    sleep(1)

    lcd.clear()


def app_animation(app):

    lcd.clear()

    lcd.write_string("Launching...")

    lcd.cursor_pos = (1, 0)
    lcd.write_string(app[:16])

    beep()

    sleep(0.6)

    lcd.clear()
