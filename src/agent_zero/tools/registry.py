from typing import Dict, Iterable, List

from agent_zero.tools.base import Tool


class ToolRegistry:
    def __init__(self, tools: Iterable[Tool] = ()):
        self._tools: Dict[str, Tool] = {}

        for tool in tools:
            self.register(tool)

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        if name not in self._tools:
            raise KeyError(f"Tool not found: {name}")

        return self._tools[name]

    def names(self) -> List[str]:
        return list(self._tools.keys())

    def describe(self) -> str:
        lines = []

        for tool in self._tools.values():
            lines.append(f"- {tool.name}: {tool.description}")

        return "\n".join(lines)