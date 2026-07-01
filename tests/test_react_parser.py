import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.agents.react import (
    ReActAction,
    parse_final_answer,
    parse_react_action,
)


class ReActParserTest(unittest.TestCase):
    def test_parse_react_action(self):
        text = """Thought: 我需要计算。
Action: calculator
Action Input: 1 + 2 * 3"""

        action = parse_react_action(text)

        self.assertEqual(action, ReActAction(name="calculator", tool_input="1 + 2 * 3"))

    def test_parse_returns_none_without_action(self):
        text = "Final Answer: 你好"

        action = parse_react_action(text)

        self.assertIsNone(action)

    def test_parse_allows_empty_action_input(self):
        text = """Action: calculator
Action Input:"""

        action = parse_react_action(text)

        self.assertEqual(action, ReActAction(name="calculator", tool_input=""))

    def test_parse_final_answer(self):
        text = "Final Answer: 结果是 7"

        answer = parse_final_answer(text)

        self.assertEqual(answer, "结果是 7")

    def test_parse_final_answer_returns_none_without_final_answer(self):
        text = "Thought: 我需要计算。"

        answer = parse_final_answer(text)

        self.assertIsNone(answer)


if __name__ == "__main__":
    unittest.main()
