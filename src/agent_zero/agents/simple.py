from dataclasses import dataclass, field
from typing import List, Optional

from agent_zero.llm.base import ChatMessage, LLMClient


@dataclass
class SimpleAgent:
    llm: LLMClient
    system_prompt: str = "你是一个简洁、可靠的 AI 助手。"
    history: List[ChatMessage] = field(default_factory=list)

    def run(self, task: str) -> str:
        messages = self._build_messages(task)
        answer = self.llm.chat(messages)

        self.history.append(ChatMessage(role="user", content=task))
        self.history.append(ChatMessage(role="assistant", content=answer))

        return answer

    def _build_messages(self, task: str) -> List[ChatMessage]:
        messages = [ChatMessage(role="system", content=self.system_prompt)]
        messages.extend(self.history)
        messages.append(ChatMessage(role="user", content=task))
        return messages

    def reset(self, system_prompt: Optional[str] = None) -> None:
        self.history.clear()
        if system_prompt is not None:
            self.system_prompt = system_prompt