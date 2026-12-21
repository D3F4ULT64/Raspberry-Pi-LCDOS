import ast
import math
import operator
import sys
from pathlib import Path

import pygame

sys.path.append(str(Path(__file__).resolve().parent.parent))
from system.display import clear, write, center, shutdown

APP_NAME = "Calculator"
APP_VERSION = "1.0"

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}
UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
MAX_VALUE = 1_000_000_000_000

def evaluate_node(node):
    if isinstance(node, ast.Expression):
        return evaluate_node(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        value = node.value
    elif isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = evaluate_node(node.left)
        right = evaluate_node(node.right)
        value = OPERATORS[type(node.op)](left, right)
    elif isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPERATORS:
        value = UNARY_OPERATORS[type(node.op)](evaluate_node(node.operand))
    else:
        raise ValueError("Unsupported expression")
    if not math.isfinite(value) or abs(value) > MAX_VALUE:
        raise ValueError("Number is too large")
    return value

def calculate(expression):
    if not expression.strip():
        raise ValueError("Enter a calculation")
    if len(expression) > 32:
        raise ValueError("Expression too long")
    tree = ast.parse(expression, mode="eval")
    return evaluate_node(tree)

def format_result(value):
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value) if isinstance(value, int) else format(value, ".8g")

pygame.init()
pygame.display.set_caption("LCD OS Calculator")
screen = pygame.display.set_mode((480, 180))
clock = pygame.time.Clock()
title_font = pygame.font.SysFont(None, 34)
main_font = pygame.font.SysFont(None, 30)
hint_font = pygame.font.SysFont(None, 22)
pygame.key.set_repeat(300, 60)

expression = ""
result_text = "Type an expression"
running = True
clear()
write(center("Calculator"), center("Ready"))

while running:
    screen.fill((25, 30, 40))
    screen.blit(title_font.render("LCD OS Calculator", True, (240, 240, 245)), (20, 16))
    screen.blit(main_font.render(expression[-28:] or "0", True, (100, 230, 180)), (20, 66))
    screen.blit(main_font.render(result_text[:30], True, (245, 210, 100)), (20, 104))
    screen.blit(hint_font.render("Enter = calculate   Backspace = erase   C = clear   Esc = exit", True, (180, 185, 195)), (20, 150))
    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                try:
                    result_text = format_result(calculate(expression))
                except SyntaxError:
                    result_text = "Invalid expression"
                except ZeroDivisionError:
                    result_text = "Cannot divide by zero"
                except (ValueError, TypeError, OverflowError) as error:
                    result_text = str(error)[:30] or "Calculation error"
                write(expression[-16:], result_text[:16])
            elif event.key == pygame.K_BACKSPACE:
                expression = expression[:-1]
                result_text = ""
                write(expression[-16:], "")
            elif event.key == pygame.K_c or (event.unicode and event.unicode.lower() == "c"):
                expression = ""
                result_text = "Cleared"
                write(center("Calculator"), center("Cleared"))
            elif event.unicode and event.unicode in "0123456789.+-*/()%":
                character = event.unicode

                if character in "+-*/%":
                    trimmed = expression.rstrip()
                    previous = trimmed[-1:] if trimmed else ""

                    if not trimmed:
                        if character not in "+-":
                            result_text = "Start with a number"
                            continue
                    elif previous in "+-*/%":
                        # Permit a signed number after multiplication/division,
                        # but stop accidental pairs such as 8 + * 2.
                        if previous not in "*/%" or character not in "+-":
                            result_text = "Use one operator"
                            write(expression[-16:], result_text[:16])
                            continue

                if len(expression) < 32:
                    expression += character
                    result_text = ""
                    write(expression[-16:], "")
    clock.tick(30)

shutdown()
pygame.quit()
