import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.tools import CalculatorTool, ToolRegistry


class ToolRegistryTest(unittest.TestCase):
    def test_register_and_get_tool(self):
        tool = CalculatorTool()
        registry = ToolRegistry()

        registry.register(tool)

        self.assertIs(registry.get("calculator"), tool)

    def test_init_with_tools(self):
        tool = CalculatorTool()
        registry = ToolRegistry([tool])

        self.assertEqual(registry.names(), ["calculator"])

    def test_get_missing_tool_raises_error(self):
        registry = ToolRegistry()

        with self.assertRaises(KeyError):
            registry.get("missing")

    def test_describe_tools(self):
        registry = ToolRegistry([CalculatorTool()])

        description = registry.describe()

        self.assertIn("calculator", description)
        self.assertIn("计算简单的数学表达式", description)


if __name__ == "__main__":
    unittest.main()