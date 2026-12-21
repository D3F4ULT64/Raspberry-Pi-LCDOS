from RPLCD.i2c import CharLCD
from time import sleep
import random
import pygame

# ---------------- LCD ----------------

lcd = CharLCD(
    'PCF8574',
    0x27,
    cols=16,
    rows=2
)

# ---------------- Xbox ----------------

pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    lcd.clear()
    lcd.write_string("No Controller")
    lcd.close(clear=True)
    pygame.quit()
    raise SystemExit("Snake requires a connected game controller.")

controller = pygame.joystick.Joystick(0)
controller.init()

# ---------------- Custom Characters ----------------

head = (
    0b00000,
    0b01110,
    0b10101,
    0b11111,
    0b11111,
    0b01110,
    0b00000,
    0b00000
)

body = (
    0b00000,
    0b11111,
    0b11111,
    0b11111,
    0b11111,
    0b11111,
    0b00000,
    0b00000
)

apple = (
    0b00100,
    0b01110,
    0b01110,
    0b11111,
    0b11111,
    0b01110,
    0b00100,
    0b00000
)

lcd.create_char(0, head)
lcd.create_char(1, body)
lcd.create_char(2, apple)

WIDTH = 16
HEIGHT = 2
SIZE = WIDTH * HEIGHT

RIGHT = 1
LEFT = -1
UP = -16
DOWN = 16


# ---------------- Helpers ----------------

def spawn_food(snake):
    while True:
        f = random.randint(0, SIZE - 1)
        if f not in snake:
            return f


def wrap_left_right(pos, direction):

    if direction == RIGHT:
        if pos % WIDTH == WIDTH - 1:
            return pos - (WIDTH - 1)
        return pos + 1

    if direction == LEFT:
        if pos % WIDTH == 0:
            return pos + (WIDTH - 1)
        return pos - 1


def nearest_vertical(head_pos, snake):

    # other row, same column
    target = (head_pos + WIDTH) % SIZE

    if target not in snake:
        return target

    row = target // WIDTH
    col = target % WIDTH

    # Search farther and farther left/right
    for d in range(1, WIDTH):

        left = (col - d) % WIDTH
        left_pos = row * WIDTH + left

        if left_pos not in snake:
            return left_pos

        right = (col + d) % WIDTH
        right_pos = row * WIDTH + right

        if right_pos not in snake:
            return right_pos

    return None


# ---------------- Main Game ----------------

while True:

    snake = [0, 1, 2]
    direction = RIGHT
    food = spawn_food(snake)

    running = True
    win = False

    while running:

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                lcd.close(clear=True)
                pygame.quit()
                raise SystemExit

        # -------- D-Pad --------

        try:
            hat = controller.get_hat(0)

            if hat == (1, 0):
                direction = RIGHT

            elif hat == (-1, 0):
                direction = LEFT

            elif hat == (0, 1):
                direction = UP

            elif hat == (0, -1):
                direction = DOWN

        except:
            pass

        # -------- Left Stick --------

        x = controller.get_axis(0)
        y = controller.get_axis(1)

        if x > 0.6:
            direction = RIGHT

        elif x < -0.6:
            direction = LEFT

        elif y < -0.6:
            direction = UP

        elif y > 0.6:
            direction = DOWN

        head_pos = snake[-1]

        if direction in (LEFT, RIGHT):

            new_head = wrap_left_right(head_pos, direction)

        else:

            new_head = nearest_vertical(head_pos, snake)

            if new_head is None:
                win = True
                running = False
                break
                        # -------- Did we move? --------

        if new_head != head_pos:

            # Self collision
            if new_head in snake:
                running = False
                break

            snake.append(new_head)

            # Eat apple
            if new_head == food:

                # Filled the whole screen?
                if len(snake) == SIZE:
                    win = True
                    running = False
                    break

                food = spawn_food(snake)

            else:
                snake.pop(0)

        # -------- Draw Screen --------

        cells = [" "] * SIZE

        for part in snake[:-1]:
            cells[part] = chr(1)

        cells[snake[-1]] = chr(0)
        cells[food] = chr(2)

        lcd.cursor_pos = (0, 0)
        lcd.write_string("".join(cells[:16]))

        lcd.cursor_pos = (1, 0)
        lcd.write_string("".join(cells[16:]))

        sleep(0.18)

    # -------- End Screen --------

    lcd.clear()

    if win:
        lcd.cursor_pos = (0, 4)
        lcd.write_string("YOU WIN!")
    else:
        lcd.cursor_pos = (0, 3)
        lcd.write_string("GAME OVER")

    score = len(snake) - 3

    lcd.cursor_pos = (1, 0)
    lcd.write_string(f"S:{score:02} A:R B:Q")

    # -------- Wait --------

    while True:

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                lcd.close(clear=True)
                pygame.quit()
                raise SystemExit

        # A = Restart
        if controller.get_button(0):
            sleep(0.25)
            lcd.clear()
            break

        # B = Quit
        if controller.get_button(1):
            lcd.close(clear=True)
            pygame.quit()
            raise SystemExit

        sleep(0.05)
