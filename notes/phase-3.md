# 阶段 3 笔记：ReAct Agent

更新时间：2026-06-01

## 阶段目标

阶段 3 的目标是把阶段 2 的显式工具调用升级为 ReAct 模式。

ReAct = Reasoning + Acting，也就是让模型先输出思考和工具调用意图，再由程序解析并执行工具，最后把工具结果作为 Observation 放回上下文，让模型继续生成最终答案。

## 当前完成情况

已完成：

- 定义 `ReActAction`
- 实现 `parse_react_action()`
- 实现 `ReActAgent.run_once()`
- 实现 `ReActAgent.run()`
- 定义 `ReActStep`
- 增加 `agent.trace` 调试追踪
- 跑通 `SequenceFakeLLM` 的多轮 ReAct 示例
- 跑通 MiniMax 真实 ReAct 示例
- 增加 ReAct parser 和 ReActAgent 测试

当前测试数量：21 个。

测试命令：

```bash
.venv/bin/python -m unittest discover -s tests
```

## 核心执行链路

```text
用户任务
  ↓
ReActAgent.run()
  ↓
LLM 输出 Thought / Action / Action Input
  ↓
parse_react_action()
  ↓
ToolRegistry.get(action.name)
  ↓
tool.run(action.tool_input)
  ↓
Observation
  ↓
Observation 写回上下文
  ↓
LLM 输出 Final Answer
```

## 当前真实示例

运行：

```bash
python examples/run_real_react_agent.py "帮我计算 1012 * 20333"
```

关键 trace：

```text
Action: calculator
Action Input: 1012 * 20333
Parsed Action: calculator
Parsed Action Input: 1012 * 20333
Observation: 20576996
```

这说明工具不是模型“口头声称”调用的，而是程序真实解析 Action 并执行了 `CalculatorTool`。

## 新增模块说明

### `ReActAction`

位置：`src/agent_zero/agents/react.py`

表示模型输出的一次工具调用意图。

字段：

- `name`：工具名
- `tool_input`：工具输入

示例：

```python
ReActAction(name="calculator", tool_input="1 + 2 * 3")
```

### `parse_react_action()`

位置：`src/agent_zero/agents/react.py`

作用：把 LLM 文本输出解析成结构化工具调用。

输入：

```text
Thought: 我需要计算。
Action: calculator
Action Input: 1 + 2 * 3
```

输出：

```python
ReActAction(name="calculator", tool_input="1 + 2 * 3")
```

如果没有 `Action`，返回 `None`。

### `ReActStep`

位置：`src/agent_zero/agents/react.py`

表示一次 ReAct 循环中的调试记录。

字段：

- `llm_output`：模型原始输出
- `action`：解析出的工具调用，可能为 `None`
- `observation`：工具执行结果，可能为 `None`

为什么需要它：

真实模型有时会“声称使用了工具”，但没有输出可解析 Action。trace 可以帮助我们确认工具是否真的被程序调用。

### `ReActAgent.run_once()`

作用：执行单轮 ReAct。

链路：

```text
LLM 输出 Action
  ↓
调用工具
  ↓
返回 Observation
```

它适合学习和测试单轮工具调用。

### `ReActAgent.run()`

作用：执行多轮 ReAct。

链路：

```text
LLM 输出 Action
  ↓
Agent 执行工具
  ↓
Observation 写回上下文
  ↓
LLM 输出 Final Answer
```

当前用 `max_steps` 防止无限循环。

## 当前经验

### 模型说用了工具，不代表真的用了工具

如果模型只输出：

```text
我使用了 calculator 工具。
Final Answer: 200
```

但没有输出：

```text
Action: calculator
Action Input: ...
```

程序就不会调用工具。

真正调用工具的证据是 trace 里出现：

```text
Parsed Action: calculator
Observation: ...
```

### 真实 ReAct 需要 prompt 约束

为了让模型稳定输出 Action，system prompt 需要明确规定格式：

- 需要工具时必须输出 `Action`
- 数学计算必须使用 `calculator`
- 不要声称调用工具，除非输出 Action
- 不要输出其他格式

### 网络和代理会影响真实 API

阶段 3 中遇到过：

- 代理导致 SSL EOF
- 网络差导致 timeout
- Python 3.9 + LibreSSL 带来兼容风险

当前解决方式：

- 使用 Python 3.12 虚拟环境
- 使用 `requests`
- 固定依赖在 `requirements.txt`
- 关闭不稳定代理后再访问 MiniMax API

## 当前限制

- parser 只支持简单的单行 `Action` / `Action Input`
- 不支持多工具并行调用
- 不支持 JSON Action 格式
- 不支持 Action Input 多行内容
- 真实模型仍可能不严格遵守格式
- 没有自动重试或格式修复机制

## 下一步计划

下一阶段建议进入“更健壮的 ReAct”或“规划 Agent”。

如果继续强化 ReAct：

- 增强 parser
- 增加格式错误重试
- 增加未知工具错误处理
- 增加最大步骤数测试
- 增加真实 API 调试开关

如果进入规划 Agent：

- 设计任务拆解结构
- 实现 Planner
- 实现 Step Executor
- 汇总多步骤结果

