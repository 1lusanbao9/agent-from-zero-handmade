import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.tools.calculator import CalculatorTool


class CalculatorToolTest(unittest.TestCase):
    def test_run_calculates_expression(self):
        tool = CalculatorTool()

        result = tool.run("1 + 2 * 3")

        self.assertEqual(result.name, "calculator")
        self.assertEqual(result.output, "7")

    def test_run_supports_negative_numbers(self):
        tool = CalculatorTool()

        result = tool.run("-3 + 5")

        self.assertEqual(result.output, "2")

    def test_run_returns_error_for_invalid_expression(self):
        tool = CalculatorTool()

        result = tool.run("hello")

        self.assertEqual(result.name, "calculator")
        self.assertIn("计算失败", result.output)

    def test_run_rejects_dangerous_expression(self):
        tool = CalculatorTool()

        result = tool.run('__import__("os").system("echo dangerous")')

        self.assertEqual(result.name, "calculator")
        self.assertIn("计算失败", result.output)


if __name__ == "__main__":
    unittest.main()