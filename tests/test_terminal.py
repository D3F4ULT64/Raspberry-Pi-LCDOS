import unittest

from lcdos_gui.apps.terminal import TerminalApp


class TerminalTests(unittest.TestCase):
    def run_block(self, mode, block):
        app = TerminalApp()
        app.mode = mode
        app.buffer = block
        app.cursor = len(block)
        app._submit()
        output, _new_cwd = app.results.get(timeout=10)
        return output

    def test_multiline_shell_block(self):
        output = self.run_block("shell", "printf 'first\\n'\nprintf 'second\\n'")
        self.assertIn("first", output)
        self.assertIn("second", output)

    def test_multiline_python_block(self):
        output = self.run_block("python", "for number in range(3):\\n    print(number)")
        self.assertIn("0", output)
        self.assertIn("1", output)
        self.assertIn("2", output)


if __name__ == "__main__":
    unittest.main()
