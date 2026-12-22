"""Calculator application with a restricted arithmetic parser."""

import ast
import math

import pygame

from .base import BaseApp
from ..theme import ACCENT, PANEL_DARK, TEXT, MUTED, draw_button, draw_text


def safe_calculate(expression):
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = node.value
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            operand = visit(node.operand)
            value = operand if isinstance(node.op, ast.UAdd) else -operand
        elif isinstance(node, ast.BinOp):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                value = left + right
            elif isinstance(node.op, ast.Sub):
                value = left - right
            elif isinstance(node.op, ast.Mult):
                value = left * right
            elif isinstance(node.op, ast.Div):
                value = left / right
            elif isinstance(node.op, ast.FloorDiv):
                value = left // right
            elif isinstance(node.op, ast.Mod):
                value = left % right
            elif isinstance(node.op, ast.Pow):
                if abs(right) > 10:
                    raise ValueError("Exponent too large")
                value = left ** right
            else:
                raise ValueError("Unsupported operator")
        else:
            raise ValueError("Only basic arithmetic is allowed")

        if isinstance(value, int) and abs(value) > 10**15:
            raise ValueError("Result is too large")
        if isinstance(value, float) and (not math.isfinite(value) or abs(value) > 10**15):
            raise ValueError("Result is too large")
        return value

    return visit(tree)


class CalculatorApp(BaseApp):
    title = "Calculator"

    def __init__(self):
        self.expression = ""
        self.result = ""
        self.keys = [
            ["7", "8", "9", "/"],
            ["4", "5", "6", "*"],
            ["1", "2", "3", "-"],
            ["C", "0", ".", "+"],
            ["(", ")", "DEL", "="],
        ]

    def _press(self, key):
        if key == "C":
            self.expression = ""
            self.result = ""
        elif key == "DEL":
            self.expression = self.expression[:-1]
        elif key == "=":
            try:
                self.result = str(safe_calculate(self.expression))
                self.expression = self.result
            except Exception as error:
                self.result = "Error: " + str(error)
        else:
            self.expression += key

    def handle_event(self, event, context):
        if event.type == pygame.TEXTINPUT:
            if all(char in "0123456789.+-*/()% " for char in event.text):
                self.expression += event.text
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self._press("=")
            elif event.key == pygame.K_BACKSPACE:
                self._press("DEL")
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for row, values in enumerate(self.keys):
                for column, key in enumerate(values):
                    rect = pygame.Rect(24 + column * 113, 75 + row * 43, 101, 36)
                    if rect.collidepoint(event.pos):
                        self._press(key)

    def draw(self, surface, area, fonts):
        pygame.draw.rect(surface, PANEL_DARK, area)
        draw_text(surface, fonts["title"], "Calculator", 14, 10, ACCENT)
        pygame.draw.rect(surface, (10, 14, 21), (18, 39, 464, 34), border_radius=6)
        draw_text(surface, fonts["mono"], self.expression[-48:] or "0", 27, 48, TEXT)
        draw_text(surface, fonts["small"], self.result[:55], 20, 77, MUTED)
        for row, values in enumerate(self.keys):
            for column, key in enumerate(values):
                rect = pygame.Rect(24 + column * 113, 104 + row * 43, 101, 36)
                draw_button(surface, rect, key, fonts["normal"], active=key == "=")
        draw_text(surface, fonts["small"], "Type with the keyboard or click the buttons.", 14, area.bottom - 17, MUTED)
