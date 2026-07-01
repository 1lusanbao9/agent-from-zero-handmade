import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.agents import ToolAgent
from agent_zero.llm import FakeLLM
from agent_zero.tools import CalculatorTool, ToolRegistry


def main() -> int:
    task = " ".join(sys.argv[1:]).strip()

    if not task:
        task = input("请输入任务：").strip()

    llm = FakeLLM(response="这是普通 LLM 回答。")
    tools = ToolRegistry([CalculatorTool()])
    agent = ToolAgent(llm=llm, tools=tools)

    answer = agent.run(task)
    print(answer)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())