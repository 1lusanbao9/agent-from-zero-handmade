import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.agents import ReActAction, ReActAgent
from agent_zero.llm import FakeLLM, SequenceFakeLLM
from agent_zero.tools import CalculatorTool, ToolRegistry


class ReActAgentTest(unittest.TestCase):
    def test_run_once_executes_tool_action(self):
        llm = FakeLLM(
            response="""Thought: 我需要计算。
Action: calculator
Action Input: 1 + 2 * 3"""
        )
        tools = ToolRegistry([CalculatorTool()])
        agent = ReActAgent(llm=llm, tools=tools)

        answer = agent.run_once("帮我计算 1 + 2 * 3")

        self.assertEqual(answer, "Observation: 7")

    def test_run_once_returns_final_answer_without_action(self):
        llm = FakeLLM(response="Final Answer: 你好")
        tools = ToolRegistry([CalculatorTool()])
        agent = ReActAgent(llm=llm, tools=tools)

        answer = agent.run_once("你好")

        self.assertEqual(answer, "Final Answer: 你好")

    def test_run_executes_tool_then_returns_final_answer(self):
        llm = SequenceFakeLLM(
            responses=[
                """Thought: 我需要计算。
Action: calculator
Action Input: 1 + 2 * 3""",
                "Final Answer: 1 + 2 * 3 = 7",
            ]
        )
        tools = ToolRegistry([CalculatorTool()])
        agent = ReActAgent(llm=llm, tools=tools)

        answer = agent.run("帮我计算 1 + 2 * 3")

        self.assertEqual(answer, "Final Answer: 1 + 2 * 3 = 7")
        self.assertEqual(len(llm.calls), 2)

    def test_run_records_trace_for_tool_action(self):
        llm = SequenceFakeLLM(
            responses=[
                """Thought: 我需要计算。
Action: calculator
Action Input: 1 + 2 * 3""",
                "Final Answer: 1 + 2 * 3 = 7",
            ]
        )
        tools = ToolRegistry([CalculatorTool()])
        agent = ReActAgent(llm=llm, tools=tools)

        agent.run("帮我计算 1 + 2 * 3")

        self.assertEqual(len(agent.trace), 2)
        self.assertEqual(
            agent.trace[0].action,
            ReActAction(name="calculator", tool_input="1 + 2 * 3"),
        )
        self.assertEqual(agent.trace[0].observation, "Observation: 7")
        self.assertIsNone(agent.trace[1].action)
        self.assertIsNone(agent.trace[1].observation)
    def test_run_handles_unknown_tool_as_observation(self):
        llm = SequenceFakeLLM(
            responses=[
                """Thought: 我想搜索。
Action: search
Action Input: Python Agent""",
                "Final Answer: 当前没有 search 工具，只能使用 calculator。",
            ]
        )
        tools = ToolRegistry([CalculatorTool()])
        agent = ReActAgent(llm=llm, tools=tools)

        answer = agent.run("搜索 Python Agent")

        self.assertEqual(answer, "Final Answer: 当前没有 search 工具，只能使用 calculator。")
        self.assertEqual(len(agent.trace), 2)
        self.assertEqual(agent.trace[0].action.name, "search")
        self.assertIn("工具 search 不存在", agent.trace[0].observation)
        self.assertIn("calculator", agent.trace[0].observation)

if __name__ == "__main__":
    unittest.main()
