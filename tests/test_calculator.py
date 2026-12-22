import unittest

from lcdos_gui.apps.calculator import safe_calculate


class CalculatorTests(unittest.TestCase):
    def test_basic_arithmetic(self):
        self.assertEqual(safe_calculate("(2 + 3) * 4"), 20)

    def test_unary_and_integer_division(self):
        self.assertEqual(safe_calculate("-7 // 2"), -4)

    def test_power_limit(self):
        with self.assertRaises(ValueError):
            safe_calculate("2 ** 11")

    def test_rejects_function_calls(self):
        with self.assertRaises(ValueError):
            safe_calculate("__import__('os').system('echo unsafe')")

    def test_rejects_large_results(self):
        with self.assertRaises(ValueError):
            safe_calculate("10 ** 16")


if __name__ == "__main__":
    unittest.main()
