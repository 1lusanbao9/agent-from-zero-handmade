import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from agent_zero.tools import CalculatorTool


def main() -> int:
    expression = " ".join(sys.argv[1:]).strip()

    if not expression:
        expression = input("请输入数学表达式：").strip()

    tool = CalculatorTool()
    result = tool.run(expression)

    print(f"{result.name}: {result.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())