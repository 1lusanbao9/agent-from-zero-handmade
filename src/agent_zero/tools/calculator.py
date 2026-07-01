import ast
import operator
from typing import Any

from agent_zero.tools.base import ToolResult


class CalculatorTool:
    name = "calculator"
    description = "计算简单的数学表达式，例如：1 + 2 * 3"

    def run(self, tool_input: str) -> ToolResult:
        try:
            value = _safe_eval(tool_input)
            return ToolResult(name=self.name, output=str(value))
        except Exception as error:
            return ToolResult(name=self.name, output=f"计算失败：{error}")


def _safe_eval(expression: str) -> Any:
    tree = ast.parse(expression, mode="eval")
    return _eval_node(tree.body)


def _eval_node(node: ast.AST) -> Any:
    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }

    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value

    if isinstance(node, ast.BinOp) and type(node.op) in operators:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        return operators[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in operators:
        operand = _eval_node(node.operand)
        return operators[type(node.op)](operand)

    raise ValueError(f"不支持的表达式：{ast.dump(node)}")