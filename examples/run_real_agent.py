import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.agents.simple import SimpleAgent
from agent_zero.llm.config import load_llm_config
from agent_zero.llm.openai_compatible import OpenAICompatibleClient


def main() -> int:
    task = " ".join(sys.argv[1:]).strip()

    if not task:
        task = input("请输入任务：").strip()

    config = load_llm_config(str(PROJECT_ROOT / ".env"))
    llm = OpenAICompatibleClient(config=config)
    agent = SimpleAgent(
        llm=llm,
        system_prompt=(
            "你是一个简洁、可靠的 AI 助手。"
            "请直接给出最终答案，不要输出思考过程，也不要输出  Weed 标签。"
        ),
    )

    answer = agent.run(task)
    print(answer)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())