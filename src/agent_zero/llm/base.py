from dataclasses import dataclass
from typing import List, Protocol


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


class LLMClient(Protocol):
    def chat(self, messages: List[ChatMessage]) -> str:
        pass
