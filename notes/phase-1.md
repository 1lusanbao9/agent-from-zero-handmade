# 阶段 1 笔记：最小 Agent

更新时间：2026-05-30

## 阶段目标

本阶段目标是从零手敲一个最小可运行 Agent，理解 Agent 的基础工程结构和执行链路。

这一阶段重点不是做复杂能力，而是搞清楚：

- Agent 和 LLM 之间如何通信
- 消息结构应该如何设计
- 如何把真实模型调用和 Agent 逻辑解耦
- 为什么需要 FakeLLM
- 如何用测试保护核心行为

## 当前完成情况

已完成：

- 创建 Python 项目基础结构
- 实现 `ChatMessage`
- 实现 `LLMClient` 协议
- 实现 `FakeLLM`
- 实现 `SimpleAgent`
- 实现 `.env` 配置读取
- 实现 `OpenAICompatibleClient`
- 成功接入 MiniMax OpenAI-compatible API
- 跑通 FakeLLM 示例
- 跑通真实模型示例
- 添加 4 个单元测试

当前还没有实现：

- 工具调用
- ReAct 循环
- 任务规划
- 记忆系统
- RAG
- 多 Agent 协作
- 完整 README

## 当前项目结构

```text
agent-from-zero-handmade/
  README.md
  .gitignore
  .env.example
  .env
  examples/
    run_fake_agent.py
    run_real_agent.py
  notes/
    phase-1.md
  src/
    agent_zero/
      __init__.py
      agents/
        __init__.py
        simple.py
      llm/
        __init__.py
        base.py
        config.py
        fake.py
        openai_compatible.py
  tests/
    test_simple_agent.py
    test_openai_compatible.py
```

说明：

- `.env` 是本地真实配置文件，不应该提交或公开。
- `.env.example` 是配置模板，可以提交。
- `src/agent_zero` 是项目源码包。
- `examples` 用来放手动运行脚本。
- `tests` 用来放自动化测试。
- `notes` 用来放阶段学习笔记。

## 核心模块说明

### `ChatMessage`

位置：`src/agent_zero/llm/base.py`

作用：表示一条聊天消息。

字段：

- `role`：消息角色，例如 `system`、`user`、`assistant`
- `content`：消息内容

示例：

```python
ChatMessage(role="user", content="什么是 Agent？")
```

为什么需要它：

LLM 聊天接口通常不是只接收一个字符串，而是接收一组消息。使用 `ChatMessage` 可以让消息结构更明确，后续也方便扩展工具调用、记忆、上下文工程等能力。

### `LLMClient`

位置：`src/agent_zero/llm/base.py`

作用：定义模型客户端协议。

当前协议：

```python
def chat(self, messages: List[ChatMessage]) -> str:
    ...
```

为什么需要它：

Agent 不应该直接依赖某个具体模型厂商。只要一个对象实现了 `chat(messages) -> str`，它就可以作为 Agent 的 LLM 后端。

目前已有两个实现：

- `FakeLLM`
- `OpenAICompatibleClient`

### `FakeLLM`

位置：`src/agent_zero/llm/fake.py`

作用：假的模型客户端。

它不会联网，也不会消耗 API，只会返回固定回答，并记录每次调用收到的消息。

为什么需要它：

- 测试 Agent 流程
- 避免测试依赖网络
- 避免测试消耗 API 额度
- 避免真实模型输出不稳定导致测试不稳定

### `SimpleAgent`

位置：`src/agent_zero/agents/simple.py`

作用：最小 Agent。

当前执行流程：

```text
用户任务
  ↓
SimpleAgent.run()
  ↓
_build_messages()
  ↓
llm.chat(messages)
  ↓
保存 user / assistant 历史
  ↓
返回 answer
```

当前能力：

- 接收用户任务
- 添加 system prompt
- 带上历史消息
- 调用 LLM
- 保存对话历史
- 支持 reset

当前限制：

- 不会调用工具
- 不会拆解任务
- 不会自我反思
- 不会检索知识库
- 不会控制循环

### `LLMConfig`

位置：`src/agent_zero/llm/config.py`

作用：保存模型调用配置。

字段：

- `base_url`
- `api_key`
- `model`

相关函数：

- `load_dotenv()`：读取 `.env`
- `load_llm_config()`：生成 `LLMConfig`

为什么需要它：

真实 API 调用需要配置。如果把配置读取逻辑直接写进模型客户端，代码会变乱。单独拆成 `config.py` 后，职责更清楚。

### `OpenAICompatibleClient`

位置：`src/agent_zero/llm/openai_compatible.py`

作用：调用 OpenAI-compatible API。

当前功能：

- 检查 API Key 是否存在
- 构造请求 payload
- 把 payload 转成 JSON bytes
- 发送 HTTP POST 请求
- 处理 HTTP 错误和网络错误
- 解析返回结果
- 返回 assistant 文本

当前已经验证：

- MiniMax 的 `https://api.minimaxi.com/v1` 可以调用成功
- `MiniMax-M2.7` 模型可以返回结果

## 当前测试

当前测试数量：4 个。

测试文件：

- `tests/test_simple_agent.py`
- `tests/test_openai_compatible.py`

覆盖内容：

- `SimpleAgent` 能返回 LLM 回答
- `SimpleAgent` 能保存历史
- `SimpleAgent` 能正确构造 system / user 消息
- `OpenAICompatibleClient` 能正确构造 OpenAI-compatible payload

当前测试命令：

```bash
python3 -m unittest discover -s tests
```

## 当前示例

FakeLLM 示例：

```bash
python3 examples/run_fake_agent.py
```

作用：不联网验证 Agent 基础链路。

真实模型示例：

```bash
python3 examples/run_real_agent.py "用一句话解释什么是 Agent"
```

作用：验证真实模型调用链路。

## 当前理解

### Agent 的最小形态

一个最小 Agent 可以先理解为：

```text
消息组织器 + LLM 调用器 + 状态记录器
```

它并不一定一开始就需要工具、记忆、规划。先把消息流和模型调用链路跑通，是最重要的第一步。

### 为什么要分层

当前项目已经分成三层：

```text
Agent 层：负责任务、历史、消息组织
LLM 层：负责模型接口和调用
配置层：负责读取环境变量
```

这样做的好处是：

- Agent 不关心 HTTP 细节
- LLM 客户端不关心业务任务
- 配置逻辑不散落在各个文件里
- 后续可以替换模型，不需要重写 Agent

### 为什么要先做 FakeLLM

真实模型调用有很多不稳定因素：

- 网络可能失败
- API Key 可能失效
- 服务可能限流
- 模型回答可能变化

FakeLLM 可以让我们只测试自己的代码逻辑，保证 Agent 的核心流程稳定。

### 为什么真实模型客户端叫 OpenAI-compatible

很多模型厂商虽然不是 OpenAI，但兼容 OpenAI 的接口格式。

典型格式：

```text
POST /chat/completions
```

请求体：

```json
{
  "model": "...",
  "messages": [...]
}
```

所以我们先实现一个通用的 `OpenAICompatibleClient`，以后可以接 MiniMax、DeepSeek、OpenAI、通义千问等兼容服务。

## 后续总计划

### 阶段 2：工具调用 Agent

目标：让 Agent 不只会回答，还能调用外部工具。

计划：

- 创建 `tools` 模块
- 定义 `Tool` 基础接口
- 实现 `CalculatorTool`
- 实现工具注册表
- 让 Agent 能根据模型输出调用工具
- 跑通第一个工具调用示例

预期交付物：

- `src/agent_zero/tools/base.py`
- `src/agent_zero/tools/calculator.py`
- `examples/run_tool_agent.py`
- 工具调用测试

### 阶段 3：ReAct Agent

目标：实现 Thought / Action / Observation / Answer 的基础循环。

计划：

- 设计 ReAct 输出格式
- 解析模型输出中的 Action
- 执行工具并生成 Observation
- 把 Observation 放回上下文
- 增加最大循环次数，避免无限循环

预期交付物：

- `ReActAgent`
- ReAct 示例脚本
- 循环控制测试

### 阶段 4：任务规划 Agent

目标：让 Agent 能先拆解任务，再逐步执行。

计划：

- 实现 Planner
- 实现 Step Executor
- 实现最终答案汇总
- 保存中间步骤
- 处理步骤失败

预期交付物：

- `planning` 模块
- `PlanAndSolveAgent`
- 任务规划示例

### 阶段 5：反思与评估

目标：让 Agent 能检查自己的回答，并建立基础评估能力。

计划：

- 实现 Reflection 流程
- 增加答案自检 prompt
- 建立小型 benchmark
- 增加 LLM-as-Judge 示例
- 记录评估结果

预期交付物：

- `evaluation` 模块
- `ReflectionAgent`
- benchmark 样例
- 评估报告模板

### 阶段 6：记忆与 RAG

目标：让 Agent 能利用外部知识。

计划：

- 实现短期记忆
- 实现长期记忆接口
- 实现文档读取
- 实现文本切分
- 实现检索增强回答流程

预期交付物：

- `memory` 模块
- 简单文档知识库
- RAG 示例脚本

### 阶段 7：上下文工程

目标：管理上下文长度和信息优先级。

计划：

- 实现 ContextBuilder
- 控制历史消息长度
- 实现对话摘要
- 实现 token 预算概念
- 区分 system、memory、tool、user 信息优先级

预期交付物：

- `context` 模块
- 上下文压缩示例
- 长对话测试

### 阶段 8：多智能体系统

目标：实现多个 Agent 的角色协作。

计划：

- Planner Agent
- Executor Agent
- Reviewer Agent
- Coordinator
- 多 Agent 通信格式
- 冲突处理策略

预期交付物：

- `multi_agent` 模块
- 多 Agent 示例
- Planner / Executor / Reviewer 协作演示

### 阶段 9：最终项目

目标：做一个个人研究与学习 Agent。

计划：

- 支持本地资料读取
- 支持总结和问答
- 支持学习计划生成
- 支持工具调用
- 支持结果复盘
- 提供 CLI 或简单 Web UI

预期交付物：

- 可运行应用
- README
- 架构图
- 示例任务
- 测试集

## 下一步

下一步进入阶段 2：工具调用 Agent。

建议先从最小工具系统开始：

1. 定义 `Tool` 接口
2. 实现 `CalculatorTool`
3. 写一个不接 LLM 的工具测试
4. 再让 Agent 接入工具

