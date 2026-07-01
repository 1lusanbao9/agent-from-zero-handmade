import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.agents import ReActAgent
from agent_zero.llm import SequenceFakeLLM
from agent_zero.tools import CalculatorTool, ToolRegistry


def main() -> int:
    task = " ".join(sys.argv[1:]).strip()

    if not task:
        task = "帮我计算 1 + 2 * 3"

    llm = SequenceFakeLLM(
        responses=[
            """Thought: 我需要使用计算器。
Action: calculator
Action Input: 1 + 2 * 3""",
            "Final Answer: 1 + 2 * 3 = 7",
        ]
    )

    tools = ToolRegistry([CalculatorTool()])
    agent = ReActAgent(llm=llm, tools=tools)

    answer = agent.run(task)

    print(answer)

    print("\nLLM 调用次数：")
    print(len(llm.calls))

    print("\n第二次发送给 LLM 的消息：")
    for message in llm.calls[1]:
        print(f"{message.role}: {message.content}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())