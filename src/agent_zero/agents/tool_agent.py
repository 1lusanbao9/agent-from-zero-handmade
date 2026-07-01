from dataclasses import dataclass

from agent_zero.agents.simple import SimpleAgent
from agent_zero.llm.base import LLMClient
from agent_zero.tools import ToolRegistry


@dataclass
class ToolAgent:
    llm: LLMClient
    tools: ToolRegistry
    system_prompt: str = "你是一个可以使用工具的 AI 助手。"

    def run(self, task: str) -> str:
        if task.startswith("calculate:"):
            expression = task.removeprefix("calculate:").strip()
            tool = self.tools.get("calculator")
            result = tool.run(expression)
            return result.output

        agent = SimpleAgent(llm=self.llm, system_prompt=self.system_prompt)
        return agent.run(task)