import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.agents import ReActAgent
from agent_zero.llm import OpenAICompatibleClient, load_llm_config
from agent_zero.tools import CalculatorTool, ToolRegistry


def main() -> int:
    task = " ".join(sys.argv[1:]).strip()

    if not task:
        task = input("请输入任务：").strip()

    config = load_llm_config(str(PROJECT_ROOT / ".env"))
    llm = OpenAICompatibleClient(config=config, timeout=120)
    tools = ToolRegistry([CalculatorTool()])
    agent = ReActAgent(llm=llm, tools=tools)

    answer = agent.run(task)
    print(answer)
    print("\nTrace:")
    for index, step in enumerate(agent.trace, start=1):
        print(f"\nStep {index}:")
        print(step.llm_output)

        if step.action is not None:
            print(f"Parsed Action: {step.action.name}")
            print(f"Parsed Action Input: {step.action.tool_input}")

        if step.observation is not None:
            print(step.observation)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())