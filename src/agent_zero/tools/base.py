from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ToolResult:
    name: str
    output: str


class Tool(Protocol):
    name: str
    description: str

    def run(self, tool_input: str) -> ToolResult:
        pass