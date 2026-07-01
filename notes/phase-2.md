# 阶段 2 笔记：工具调用 Agent

更新时间：2026-05-31

## 阶段目标

阶段 2 的目标是让 Agent 从“只能调用 LLM 回答”升级为“能够调用工具完成确定性任务”。

这一阶段暂时不让 LLM 自动决定工具调用，而是先用明确规则实现工具调用链路：

```text
calculate: 1 + 2 * 3
  ↓
ToolAgent
  ↓
ToolRegistry
  ↓
CalculatorTool
  ↓
ToolResult
```

这样可以先理解工具系统的工程结构，再进入 ReAct 自动工具调用。

## 当前完成情况

已完成：

- 定义 `ToolResult`
- 定义 `Tool` 协议
- 实现 `CalculatorTool`
- 实现 `ToolRegistry`
- 实现第一版 `ToolAgent`
- 添加工具模块统一导出
- 添加计算器工具示例
- 添加 ToolAgent 示例
- 添加工具相关测试

当前测试数量：14 个。

测试命令：

```bash
python3 -m unittest discover -s tests
```

当前结果：

```text
Ran 14 tests

OK
```

## 新增项目结构

```text
src/
  agent_zero/
    tools/
      __init__.py
      base.py
      calculator.py
      registry.py
    agents/
      tool_agent.py

examples/
  run_calculator_tool.py
  run_tool_agent.py

tests/
  test_calculator_tool.py
  test_tool_registry.py
  test_tool_agent.py
```

## 核心模块说明

### `ToolResult`

位置：`src/agent_zero/tools/base.py`

作用：统一表示工具运行结果。

字段：

- `name`：工具名称
- `output`：工具输出

示例：

```python
ToolResult(name="calculator", output="7")
```

为什么需要它：

Agent 后续可能调用多个工具。结果里保留工具名称，可以让 Agent 知道 observation 来自哪个工具。

### `Tool`

位置：`src/agent_zero/tools/base.py`

作用：定义工具协议。

一个工具需要具备：

```python
name: str
description: str
run(tool_input: str) -> ToolResult
```

为什么需要它：

Agent 不应该依赖某一个具体工具类。只要某个对象符合 `Tool` 协议，就可以被注册和调用。

### `CalculatorTool`

位置：`src/agent_zero/tools/calculator.py`

作用：计算简单数学表达式。

示例：

```bash
python3 examples/run_calculator_tool.py "1 + 2 * 3"
```

输出：

```text
calculator: 7
```

为什么不用 `eval()`：

`eval()` 可以执行任意 Python 代码，存在安全风险。当前实现使用 `ast.parse()` 把表达式解析成语法树，并只允许白名单里的数学操作。

当前允许：

- 加法
- 减法
- 乘法
- 除法
- 乘方
- 负号
- 整数和浮点数

当前会拒绝：

- 函数调用
- 模块导入
- 字符串操作
- 属性访问
- 变量引用
- 其他任意 Python 代码

危险输入示例：

```bash
python3 examples/run_calculator_tool.py '__import__("os").system("echo dangerous")'
```

结果：

```text
calculator: 计算失败：...
```

这说明危险代码没有被执行。

### `ToolRegistry`

位置：`src/agent_zero/tools/registry.py`

作用：管理工具。

当前能力：

- 注册工具
- 根据名称获取工具
- 返回所有工具名
- 生成工具描述文本

示例：

```python
registry = ToolRegistry([CalculatorTool()])
tool = registry.get("calculator")
result = tool.run("1 + 2")
```

为什么需要它：

未来工具会越来越多，Agent 需要一个统一入口管理工具，而不是在 Agent 里直接写死 `CalculatorTool()`。

### `ToolAgent`

位置：`src/agent_zero/agents/tool_agent.py`

作用：第一版能使用工具的 Agent。

当前规则：

```text
如果用户输入以 calculate: 开头
  调用 calculator 工具
否则
  回退到 SimpleAgent 普通聊天
```

示例：

```bash
python3 examples/run_tool_agent.py "calculate: 1 + 2 * 3"
```

输出：

```text
7
```

普通聊天示例：

```bash
python3 examples/run_tool_agent.py "你好"
```

输出：

```text
这是普通 LLM 回答。
```

说明：当前示例里普通聊天使用的是 `FakeLLM`，所以不会联网。

## 当前执行链路

### 工具直接运行

```text
用户输入表达式
  ↓
run_calculator_tool.py
  ↓
CalculatorTool.run()
  ↓
_safe_eval()
  ↓
ToolResult
  ↓
打印结果
```

### Agent 调用工具

```text
用户输入：calculate: 1 + 2 * 3
  ↓
ToolAgent.run()
  ↓
识别 calculate: 前缀
  ↓
ToolRegistry.get("calculator")
  ↓
CalculatorTool.run("1 + 2 * 3")
  ↓
返回 "7"
```

### Agent 回退普通聊天

```text
用户输入：你好
  ↓
ToolAgent.run()
  ↓
未匹配工具规则
  ↓
SimpleAgent.run()
  ↓
LLMClient.chat()
  ↓
返回普通回答
```

## 当前理解

### 为什么 Agent 需要工具

LLM 擅长语言理解和推理，但不擅长稳定执行确定性任务。

工具可以负责：

- 精确计算
- 访问文件
- 查询数据库
- 调用 API
- 搜索资料
- 执行代码

Agent 负责：

- 理解任务
- 判断是否需要工具
- 调用工具
- 整合工具结果
- 给出最终回答

### 为什么先做 CalculatorTool

计算器不是最终目标，而是最适合学习工具机制的第一个例子。

原因：

- 输入清晰
- 输出清晰
- 易于测试
- 风险可控
- 能展示工具调用的完整链路

### 为什么先用 `calculate:` 前缀

当前阶段还没有让 LLM 自动选择工具。

使用明确前缀可以先把工具系统的工程链路跑通：

```text
识别意图
查找工具
调用工具
返回结果
```

等这个链路稳定后，再进入 ReAct，让 LLM 输出工具调用指令。

## 当前测试覆盖

### `test_calculator_tool.py`

覆盖：

- 普通表达式计算
- 负数计算
- 非法输入处理
- 危险表达式拒绝

### `test_tool_registry.py`

覆盖：

- 注册并获取工具
- 初始化时传入工具
- 获取不存在工具时报错
- 生成工具描述

### `test_tool_agent.py`

覆盖：

- `calculate:` 输入会调用 calculator 工具
- 普通输入会回退到 LLM
- 工具调用时不会调用 LLM

## 阶段 2 当前状态

阶段 2 已完成基础版本：

```text
显式工具调用 Agent
```

它还不是完整 ReAct Agent，因为工具选择目前依赖规则前缀，而不是 LLM 自主输出 Action。

## 下一步计划：ReAct 雏形

下一步进入 ReAct Agent。

目标：

让 LLM 输出类似下面的结构：

```text
Thought: 我需要计算这个表达式。
Action: calculator
Action Input: 1 + 2 * 3
```

Agent 解析后执行工具：

```text
Observation: 7
```

然后把 Observation 放回上下文，让 LLM 生成最终答案。

计划步骤：

1. 设计 ReAct 输出格式
2. 编写 Action 解析器
3. 让 Agent 根据 Action 调用工具
4. 把 Observation 写回消息
5. 增加最大循环次数
6. 编写 ReAct 示例和测试

