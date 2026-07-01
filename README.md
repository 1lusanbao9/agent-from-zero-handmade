# Agent From Zero Handmade

这是一个从零手敲的 Agent 学习项目。

项目不直接依赖成熟 Agent 框架，而是逐步实现消息结构、LLM 客户端、工具系统、ReAct 循环和执行追踪，以理解 Agent 的核心原理和 Python 工程组织方式。

## 已实现功能

- `ChatMessage` 与 `LLMClient` 基础抽象
- `FakeLLM` 与多轮 `SequenceFakeLLM`
- OpenAI-compatible API 客户端
- MiniMax 模型接入
- `SimpleAgent` 基础对话与历史记录
- `CalculatorTool` 安全数学计算
- `ToolRegistry` 工具注册与查找
- `ToolAgent` 显式工具调用
- `ReActAgent` 多轮思考、行动和观察循环
- ReAct Action 与 Final Answer 解析
- 未知工具反馈
- Agent 执行 Trace
- 自动化单元测试

## 执行流程

```text
用户任务
  ↓
ReActAgent
  ↓
LLM 输出 Action / Action Input
  ↓
解析工具调用
  ↓
ToolRegistry 查找工具
  ↓
工具执行
  ↓
Observation 写回上下文
  ↓
LLM 输出 Final Answer
```

## 项目结构

```text
agent-from-zero-handmade/
  README.md
  requirements.txt
  .env.example
  src/
    agent_zero/
      agents/
        simple.py
        tool_agent.py
        react.py
      llm/
        base.py
        config.py
        fake.py
        openai_compatible.py
      tools/
        base.py
        calculator.py
        registry.py
  examples/
    run_fake_agent.py
    run_real_agent.py
    run_calculator_tool.py
    run_tool_agent.py
    run_fake_react_agent.py
    run_real_react_agent.py
  tests/
  notes/
```

## 环境要求

- Python 3.12+
- OpenAI-compatible 模型 API

项目当前使用 MiniMax 进行真实模型验证，但客户端可以接入其他 OpenAI-compatible 服务。

## 安装

创建并激活虚拟环境：

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

安装依赖：

```bash
python -m pip install -r requirements.txt
```

## 配置模型

复制配置模板：

```bash
cp .env.example .env
```

在 `.env` 中填写自己的配置：

```env
OPENAI_BASE_URL=你的 API 地址
OPENAI_API_KEY=你的 API Key
OPENAI_MODEL=模型名称
```

`.env` 已加入 `.gitignore`，不要把真实 API Key 提交到 Git。

## 运行示例

不调用真实 API 的最小 Agent：

```bash
python examples/run_fake_agent.py
```

计算器工具：

```bash
python examples/run_calculator_tool.py "1 + 2 * 3"
```

显式工具调用 Agent：

```bash
python examples/run_tool_agent.py "calculate: 1 + 2 * 3"
```

FakeLLM ReAct 流程：

```bash
python examples/run_fake_react_agent.py
```

真实模型 ReAct 流程：

```bash
python examples/run_real_react_agent.py "帮我计算 1012 * 20333"
```

真实 ReAct 示例会打印 Trace，用于确认工具是否被程序真正调用。

## 运行测试

```bash
python -m unittest discover -s tests
```

当前测试覆盖：

- SimpleAgent 消息与历史记录
- OpenAI-compatible 请求 payload
- CalculatorTool 正常、非法及危险输入
- ToolRegistry 注册与查找
- ToolAgent 工具调用与 LLM 回退
- ReAct Action 与 Final Answer 解析
- ReAct 多轮执行、未知工具与 Trace

## 学习进度

- 阶段 1：最小 Agent
- 阶段 2：工具调用 Agent
- 阶段 3：ReAct Agent
- 阶段 3.5：ReAct 可靠性加固
- 阶段 4：Planning Agent，进行中

每个阶段的学习小结保存在 `notes/`。

## 安全说明

计算器工具没有使用 Python `eval()`，而是通过 AST 白名单限制可执行表达式。

真实 API Key 仅应保存在本地 `.env`，不得写入源码、示例、测试或提交历史。
