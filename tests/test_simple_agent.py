import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import unittest

from agent_zero.agents.simple import SimpleAgent
from agent_zero.llm.base import ChatMessage
from agent_zero.llm.fake import FakeLLM


class SimpleAgentTest(unittest.TestCase):
    def test_run_returns_llm_response(self):
        llm = FakeLLM(response="测试回答")
        agent = SimpleAgent(llm=llm)

        answer = agent.run("你好")

        self.assertEqual(answer, "测试回答")

    def test_run_records_history(self):
        llm = FakeLLM(response="测试回答")
        agent = SimpleAgent(llm=llm)

        agent.run("你好")

        self.assertEqual(agent.history[0], ChatMessage(role="user", content="你好"))
        self.assertEqual(agent.history[1], ChatMessage(role="assistant", content="测试回答"))

    def test_run_sends_system_prompt_and_user_task(self):
        llm = FakeLLM(response="测试回答")
        agent = SimpleAgent(llm=llm, system_prompt="系统提示")

        agent.run("任务")

        self.assertEqual(llm.calls[0][0], ChatMessage(role="system", content="系统提示"))
        self.assertEqual(llm.calls[0][-1], ChatMessage(role="user", content="任务"))


if __name__ == "__main__":
    unittest.main()