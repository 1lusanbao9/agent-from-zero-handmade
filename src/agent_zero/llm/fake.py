from typing import List

from agent_zero.llm.base import ChatMessage


class FakeLLM:
    def __init__(self, response: str = "这是一个测试回答"):
        self.response = response
        self.calls: List[List[ChatMessage]] = []

    def chat(self, messages: List[ChatMessage]) -> str:
        self.calls.append(messages)
        return self.response

class SequenceFakeLLM:
    def __init__(self, responses: List[str]):
        self.responses = responses
        self.calls: List[List[ChatMessage]] = []

    def chat(self, messages: List[ChatMessage]) -> str:
        self.calls.append(messages)

        if not self.responses:
            raise RuntimeError("SequenceFakeLLM has no more responses.")

        return self.responses.pop(0)