import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.agents import ToolAgent
from agent_zero.llm import FakeLLM
from agent_zero.tools import CalculatorTool, ToolRegistry


class ToolAgentTest(unittest.TestCase):
    def test_run_uses_calculator_tool(self):
        llm = FakeLLM(response="普通回答")
        tools = ToolRegistry([CalculatorTool()])
        agent = ToolAgent(llm=llm, tools=tools)

        answer = agent.run("calculate: 1 + 2 * 3")

        self.assertEqual(answer, "7")
        self.assertEqual(len(llm.calls), 0)

    def test_run_falls_back_to_llm(self):
        llm = FakeLLM(response="普通回答")
        tools = ToolRegistry([CalculatorTool()])
        agent = ToolAgent(llm=llm, tools=tools)

        answer = agent.run("你好")

        self.assertEqual(answer, "普通回答")
        self.assertEqual(len(llm.calls), 1)


if __name__ == "__main__":
    unittest.main()