import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.llm.base import ChatMessage
from agent_zero.llm.openai_compatible import build_chat_payload


class OpenAICompatibleClientTest(unittest.TestCase):
    def test_build_chat_payload(self):
        messages = [
            ChatMessage(role="system", content="系统提示"),
            ChatMessage(role="user", content="你好"),
        ]

        payload = build_chat_payload("test-model", messages)

        self.assertEqual(payload["model"], "test-model")
        self.assertEqual(
            payload["messages"],
            [
                {"role": "system", "content": "系统提示"},
                {"role": "user", "content": "你好"},
            ],
        )


if __name__ == "__main__":
    unittest.main()