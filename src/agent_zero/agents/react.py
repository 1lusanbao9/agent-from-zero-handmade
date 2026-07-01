from dataclasses import dataclass, field
from typing import List, Optional

from agent_zero.llm.base import ChatMessage, LLMClient
from agent_zero.tools import ToolRegistry


@dataclass(frozen=True)
class ReActAction:
    name: str
    tool_input: str


@dataclass(frozen=True)
class ReActStep:
    llm_output: str
    action: Optional[ReActAction] = None
    observation: Optional[str] = None


def parse_react_action(text: str) -> Optional[ReActAction]:
    action_name = None
    action_input = None

    for raw_line in text.splitlines():
        line = raw_line.strip()

        if line.startswith("Action:"):
            action_name = line.removeprefix("Action:").strip()

        if line.startswith("Action Input:"):
            action_input = line.removeprefix("Action Input:").strip()

    if not action_name or action_input is None:
        return None

    return ReActAction(name=action_name, tool_input=action_input)


def parse_final_answer(text: str) -> Optional[str]:
    for raw_line in text.splitlines():
        line = raw_line.strip()

        if line.startswith("Final Answer:"):
            return line.removeprefix("Final Answer:").strip()

    return None


@dataclass
class ReActAgent:
    llm: LLMClient
    tools: ToolRegistry
    system_prompt: str = (
        "你是一个 ReAct Agent。\n"
        "你必须严格按照下面两种格式之一输出。\n\n"
        "如果任务需要使用工具，尤其是任何数学计算，必须输出：\n"
        "Thought: 你的思考\n"
        "Action: 工具名\n"
        "Action Input: 工具输入\n\n"
        "如果已经得到最终答案，或者不需要工具，才输出：\n"
        "Final Answer: 最终答案\n\n"
        "重要规则：\n"
        "- 只要涉及数学计算，就必须使用 calculator 工具。\n"
        "- 不要自己心算数学结果。\n"
        "- 不要声称已经调用工具，除非你输出 Action。\n"
        "- 不要输出其他格式。"
    )
    trace: List[ReActStep] = field(default_factory=list)

    def run_once(self, task: str) -> str:
        messages = [
            ChatMessage(role="system", content=self._build_system_prompt()),
            ChatMessage(role="user", content=task),
        ]

        llm_output = self.llm.chat(messages)
        action = parse_react_action(llm_output)

        if action is None:
            return llm_output

        tool = self.tools.get(action.name)
        result = tool.run(action.tool_input)

        return f"Observation: {result.output}"

    def run(self, task: str, max_steps: int = 3) -> str:
        self.trace.clear()

        messages = [
            ChatMessage(role="system", content=self._build_system_prompt()),
            ChatMessage(role="user", content=task),
        ]

        for _ in range(max_steps):
            llm_output = self.llm.chat(messages)
            action = parse_react_action(llm_output)

            if action is None:
                self.trace.append(ReActStep(llm_output=llm_output))
                return llm_output

            try:
                tool = self.tools.get(action.name)
                result = tool.run(action.tool_input)
                observation = f"Observation: {result.output}"
            except KeyError:
                available_tools = ", ".join(self.tools.names())
                observation = (
                    f"Observation: 工具 {action.name} 不存在。"
                    f"可用工具：{available_tools}"
                )

            self.trace.append(
                ReActStep(
                    llm_output=llm_output,
                    action=action,
                    observation=observation,
                )
            )

            messages.append(ChatMessage(role="assistant", content=llm_output))
            messages.append(ChatMessage(role="user", content=observation))

        return "达到最大步骤数，未得到最终答案。"

    def _build_system_prompt(self) -> str:
        return (
            f"{self.system_prompt}\n\n"
            f"可用工具：\n{self.tools.describe()}"
        )
