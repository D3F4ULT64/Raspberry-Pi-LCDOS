import random
import sys
from pathlib import Path

import pygame

sys.path.append(str(Path(__file__).resolve().parent.parent))
from system.display import clear, write, center, shutdown

APP_NAME = "Dice"
APP_VERSION = "1.0"

pygame.init()
pygame.display.set_caption("LCD OS Dice")
screen = pygame.display.set_mode((420, 170))
clock = pygame.time.Clock()
title_font = pygame.font.SysFont(None, 36)
dice_font = pygame.font.SysFont(None, 52)
hint_font = pygame.font.SysFont(None, 23)

dice_count = 1
rolls = []
running = True
clear()
write(center("Dice Roller"), center("SPACE to roll"))

def roll_dice():
    return [random.randint(1, 6) for _ in range(dice_count)]

while running:
    screen.fill((28, 34, 48))
    screen.blit(title_font.render("LCD OS Dice Roller", True, (245, 245, 250)), (20, 18))
    if rolls:
        result = " + ".join(str(value) for value in rolls)
        screen.blit(dice_font.render(result, True, (110, 225, 175)), (20, 62))
        screen.blit(hint_font.render("Total: " + str(sum(rolls)), True, (245, 210, 100)), (22, 119))
    else:
        screen.blit(dice_font.render("Ready to roll!", True, (110, 225, 175)), (20, 70))
        screen.blit(hint_font.render("Press SPACE or ENTER", True, (245, 210, 100)), (22, 123))
    screen.blit(hint_font.render("1 or 2 = dice count   SPACE = roll   Esc = exit", True, (180, 185, 195)), (20, 148))
    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key in (pygame.K_1, pygame.K_KP1):
                dice_count = 1
                rolls = []
                write(center("1 Die"), center("SPACE to roll"))
            elif event.key in (pygame.K_2, pygame.K_KP2):
                dice_count = 2
                rolls = []
                write(center("2 Dice"), center("SPACE to roll"))
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                rolls = roll_dice()
                result = " + ".join(str(value) for value in rolls)
                write("Dice: " + str(dice_count), (result + " = " + str(sum(rolls)))[:16])
    clock.tick(30)

shutdown()
pygame.quit()
