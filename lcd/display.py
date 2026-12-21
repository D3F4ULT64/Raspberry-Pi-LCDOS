from RPLCD.i2c import CharLCD

lcd = CharLCD(
    'PCF8574',
    0x27,
    cols=16,
    rows=2
)

def write(line1="", line2=""):
    lcd.clear()

    lcd.cursor_pos = (0, 0)
    lcd.write_string(line1[:16].ljust(16))

    lcd.cursor_pos = (1, 0)
    lcd.write_string(line2[:16].ljust(16))
