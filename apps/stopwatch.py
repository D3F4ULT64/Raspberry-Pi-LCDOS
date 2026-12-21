from RPLCD.i2c import CharLCD
from gpiozero import Buzzer
from time import sleep
import pygame
import time

# ---------- LCD ----------

lcd = CharLCD(
    'PCF8574',
    0x27,
    cols=16,
    rows=2
)

lcd.clear()

# ---------- Buzzer ----------

buzzer = Buzzer(18)

# ---------- Pygame ----------

pygame.init()

WIDTH = 300
HEIGHT = 120

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("LCD OS Stopwatch")

font = pygame.font.SysFont(None, 40)

button = pygame.Rect(50, 30, 200, 60)

running = True

start = time.time()

last = ""

while running:

    elapsed = time.time() - start

    minutes = int(elapsed // 60)
    seconds = elapsed % 60

    text = f"{minutes:02}:{seconds:05.2f}"

    if text != last:

        lcd.cursor_pos = (0, 0)
        lcd.write_string("Stopwatch      ")

        lcd.cursor_pos = (1, 0)
        lcd.write_string(text.ljust(16))

        last = text

    screen.fill((40, 40, 40))

    pygame.draw.rect(screen, (220, 50, 50), button)

    label = font.render("STOP", True, (255,255,255))
    screen.blit(label, (95, 45))

    pygame.display.flip()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            if button.collidepoint(event.pos):

                buzzer.on()
                sleep(0.15)
                buzzer.off()

                lcd.clear()

                lcd.cursor_pos = (0,0)
                lcd.write_string("Finished")

                lcd.cursor_pos = (1,0)
                lcd.write_string(text.ljust(16))

                sleep(3)

                running = False

pygame.quit()
lcd.close(clear=True)
buzzer.close()
