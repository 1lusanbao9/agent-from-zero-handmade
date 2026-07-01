import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.agents.simple import SimpleAgent
from agent_zero.llm.fake import FakeLLM


def main() -> int:
    llm = FakeLLM(response="这是 FakeLLM 返回的测试回答。")
    agent = SimpleAgent(llm=llm)

    answer = agent.run("什么是 Agent？")

    print("Agent 回答：")
    print(answer)

    print("\n发送给 LLM 的消息：")
    for message in llm.calls[0]:
        print(f"{message.role}: {message.content}")

    print("\nAgent 历史：")
    for message in agent.history:
        print(f"{message.role}: {message.content}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())