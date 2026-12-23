"""A calculator with a restricted arithmetic expression parser."""

import ast
import operator

from PySide6.QtWidgets import (
    QGridLayout,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


_ALLOWED = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def calculate(expression: str):
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED:
            left = visit(node.left)
            right = visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Exponent is too large")
            result = _ALLOWED[type(node.op)](left, right)
            if abs(result) > 1e100:
                raise ValueError("Result is too large")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED:
            return _ALLOWED[type(node.op)](visit(node.operand))
        raise ValueError("Only basic arithmetic is supported")

    return visit(tree)


class CalculatorWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.display = QLineEdit()
        self.display.setAlignment(__import__("PySide6.QtCore", fromlist=["Qt"]).Qt.AlignRight)
        self.display.setPlaceholderText("0")
        self.display.returnPressed.connect(self.evaluate)

        grid = QGridLayout()
        keys = [
            ("7", 0, 0), ("8", 0, 1), ("9", 0, 2), ("÷", 0, 3),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2), ("×", 1, 3),
            ("1", 2, 0), ("2", 2, 1), ("3", 2, 2), ("−", 2, 3),
            ("0", 3, 0), (".", 3, 1), ("(", 3, 2), ("+", 3, 3),
            (")", 4, 0), ("%", 4, 1), ("C", 4, 2), ("=", 4, 3),
        ]
        for label, row, column in keys:
            button = QPushButton(label)
            button.setMinimumSize(52, 42)
            button.clicked.connect(lambda checked=False, value=label: self.press(value))
            grid.addWidget(button, row, column)

        layout = QVBoxLayout(self)
        layout.addWidget(self.display)
        layout.addLayout(grid)

    def press(self, value):
        if value == "C":
            self.display.clear()
        elif value == "=":
            self.evaluate()
        else:
            self.display.insert({
                "÷": "/", "×": "*", "−": "-"
            }.get(value, value))

    def evaluate(self):
        expression = self.display.text().strip()
        try:
            result = calculate(expression)
            self.display.setText(str(result))
        except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as error:
            self.display.setText(f"Error: {error}")
