<p align="center">
  <img src="https://img.shields.io/badge/agent--harness--scaffold-0.1.0-blue" alt="agent-harness-scaffold 版本">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/status-stable-success" alt="状态">
  <img src="https://img.shields.io/badge/bilingual-EN%20%E4%B8%AD-orange" alt="中英双语">
</p>

<h1 align="center">agent-harness-scaffold</h1>

<p align="center">
  <strong>生产级 Agent 脚手架：OpenAI Agents SDK + Harness 外骨骼 + Agent Loop + 全链路可观测性</strong>
</p>

<p align="center">
  <a href="./README.md">English</a>
</p>

<p align="center">
  <b>新项目搭建 · 老项目改造 · 受控 Loop · 全链路可追踪可度量</b>
</p>

---

## 目录

- [是什么](#是什么)
- [为什么需要](#为什么需要)
- [核心概念](#核心概念)
- [仓库结构](#仓库结构)
- [快速开始](#快速开始)
- [配置](#配置)
- [功能与用法](#功能与用法)
- [老项目改造接入](#老项目改造接入)
- [安全边界与设计原则](#安全边界与设计原则)
- [验证与测试](#验证与测试)
- [FAQ](#faq)
- [路线图](#路线图)
- [贡献指南](#贡献指南)
- [License](#license)
- [维护者](#维护者)

## 是什么

`agent-harness-scaffold` 是基于 **OpenAI Agents Python SDK** 的生产级 Agent 工程脚手架。它在 SDK 原生 Agent Loop 之外，注入 **Harness 外骨骼**（熔断、护栏、生命周期钩子、异常兜底）与 **调度监控可观测层**（`trace_id` / `run_id` / `step_index` 全链路透传、结构化 JSON 日志、Trace 导出与标准化 `RunMetrics`）。

适用于两类场景：

- **从零搭建新项目**：用本脚手架起步，第一天就有受控、可观测的 Agent Loop。
- **老项目渐进式 AI 化**：开箱即用的 `call_legacy_sync` + `@safe_tool` 适配器，零修改包装存量阻塞式业务代码，逐步演进。

一条命令即可重新生成整个脚手架（`python3 init_agent_scaffold.py`），本仓库同时也是一个自包含的项目生成器。

> **证据优先**：每次执行结束都会在磁盘落一条 `RunMetrics`（状态、轮数、Token、耗时、工具健康度），可直接对接未来的 Agent 调度监控平台。

## 为什么需要

笔记本里能跑的 Agent 演示，到生产环境往往直接崩。本脚手架用可验证的工程手段替代常见的"图快"写法：

| 常见反例 | 本脚手架的解法 |
|---|---|
| 手写 `while True` 裸循环调大模型 | SDK 原生 `Runner` Loop，统一收口在 `HarnessRunner.execute()` |
| 工具异常未捕获，直接炸断对话 | `@safe_tool` 把失败转成 LLM 可感知的 `[TOOL_ERROR]` 文本，下一轮自愈 |
| 超大工具输出撑爆上下文窗口 | `truncate_tool_output` 对每个工具返回值强制截断 |
| 日志满天飞、`print` 到处都是 | 一套 `trace_id` / `run_id` / `step_index` 链路，`contextvars` 自动注入每条日志 |
| "跑通一次就行" | 成功、超时、超步数、护栏、异常每次都会落盘 `RunMetrics` + Trace JSONL |
| 换个框架就要推倒老代码重写 | 绞杀者模式：`call_legacy_sync` + `@safe_tool` 零侵入包装同步代码，老逻辑不动 |

**一句话总结**：Agent 工程的硬骨头——Loop 稳定性、上下文安全、可观测性、老项目接入——都已替你解决，你只需要交付业务逻辑，不需要重造基础设施。

## 核心概念

- **SDK 原生 Agent Loop（执行引擎）**：由 OpenAI Agents SDK 的 `Runner` 驱动 `思考 → 调用工具 → 获得结果 → 再思考` 的多轮状态机，禁止手写裸循环。
- **Harness 外骨骼（控制层）**：`agent_app.harness` 围绕 `Runner` 注入熔断（`max_turns` / `timeout`）、风控护栏（`Guardrails`）、生命周期钩子（`HarnessRunHooks`）与异常兜底。
- **观测性底座（调度监控层）**：`contextvars` + `structlog` + `MonitorTracingProcessor` + `RunMetrics`，把每次非确定性推理转化为可追踪、可告警、可评测的结构化数据。
- **全链路标识规范**：`trace_id`（`trace_<32位hex>`）贯穿一次用户请求；`run_id` 标识单次 `HarnessRunner.execute`；`step_index` 对每轮 LLM 调用自增；`span_id` 由 SDK 生成，定位单步耗时与报错节点。
- **Agent 统一注册**：所有对外服务的 Agent 必须注册到 `AgentRegistry`，为调度平台提供统一发现与路由。

## 仓库结构

```text
agent-harness-scaffold/
├── AGENT.md                                # AI 协作宪法（放根目录自动生效）
├── pyproject.toml                          # 依赖、构建（hatchling）与 pytest 配置
├── LICENSE                                 # MIT
├── .gitignore                              # 排除 env / 缓存 / 构建产物
├── .gitattributes                          # LF 行尾统一
├── .env.example                            # 全部配置键，无真实密钥
├── init_agent_scaffold.py                  # 一键生成完整 28 文件脚手架到任意目录
├── docs/
│   └── AGENT_SPEC.md                       # 架构规范与观测性数据契约
├── .agent/
│   └── skills/
│       └── agent-harness-architect/SKILL.md  # 新建 / 老项目改造引导 Skill
├── legacy_code_example.py                  # 老项目存量同步代码示例（零修改复用）
├── src/
│   └── agent_app/
│       ├── core/                           # Settings + contextvars 透传 AgentContext
│       ├── observability/                  # structlog JSON 日志、TracingProcessor、RunMetrics
│       ├── harness/                        # HarnessRunner、RunHooks、Guardrails
│       ├── tools/                          # @safe_tool、截断、老代码适配器
│       ├── agents/                         # AgentRegistry 注册中心 + 示例订单 Agent
│       └── main.py                         # 演示启动入口
└── tests/
    └── unit/
        └── test_tools_and_context.py       # 单元测试（3 个用例）
```

| 路径 | 职责 |
|---|---|
| `AGENT.md` | 项目宪法：架构铁律（禁止裸 Loop、禁止绕过 Harness、Agent 必须注册）、工具开发规范、可观测性红线。 |
| `init_agent_scaffold.py` | 独立生成器，把全部 28 个文件（含自身）生成到目标目录。 |
| `src/agent_app/core/config.py` | pydantic-settings 的 `Settings`，从 `.env` 读取并带默认值。 |
| `src/agent_app/core/context.py` | `AgentContext` 数据类 + `contextvars` 绑定/重置；`trace_id` / `run_id` 生成器。 |
| `src/agent_app/harness/runner.py` | `HarnessRunner.execute()` —— 唯一受权入口：超时、max-turns、护栏/异常处理、Trace 与指标落盘。 |
| `src/agent_app/harness/hooks.py` | `HarnessRunHooks` —— 轮数计数、工具耗时/错误累积、handoff 计数。 |
| `src/agent_app/harness/guardrails.py` | `basic_safety_guardrail` —— 通过 `BLOCKED_PATTERNS` 拦截注入/高危指令。 |
| `src/agent_app/tools/base.py` | `@safe_tool`（异常转 `[TOOL_ERROR]` + 截断）、`truncate_tool_output`、`call_legacy_sync`。 |
| `src/agent_app/observability/metrics.py` | `RunMetrics` Pydantic 契约，JSONL 落盘。 |
| `src/agent_app/observability/tracing.py` | `MonitorTracingProcessor` —— SDK Trace/Span 事件转 JSONL。 |
| `src/agent_app/observability/logger.py` | structlog JSON 日志，自动注入链路上下文。 |
| `src/agent_app/agents/registry.py` | `AgentRegistry` —— 注册 / 获取 / 列举 Agent。 |

## 快速开始

**环境要求：** Python ≥ 3.11，[uv](https://docs.astral.sh/uv/)（或 pip）。

**1. 同步依赖**

```bash
uv sync
# 或：pip install -e ".[dev]"
```

**2. 配置环境变量**

```bash
cp .env.example .env
# 编辑 .env，填入 OPENAI_API_KEY
```

**3. 运行示例 Agent**

```bash
PYTHONPATH=.:src python -m agent_app.main
```

**4. 查看观测性产物**

- 控制台：带 `trace_id` / `run_id` / `step_index` 的结构化 JSON 日志。
- `logs/agent_traces.jsonl`：全链路 Trace & Span 记录。
- `logs/agent_metrics.jsonl`：每次执行一条 `RunMetrics` —— 状态、轮数、Token、耗时、工具健康度。

**运行测试**

```bash
uv run --locked pytest -q
# → 3 passed
```

## 配置

全部配置项位于 `.env`（参考 `.env.example`），缺省键回落到 `src/agent_app/core/config.py` 的默认值。

| 键 | 默认值 | 含义 |
|---|---|---|
| `OPENAI_API_KEY` | — | OpenAI API Key，**运行示例 Agent 必需**。 |
| `DEFAULT_MODEL` | `gpt-4.1-mini` | 示例 Agent 使用的模型。 |
| `DEFAULT_MAX_TURNS` | `10` | 熔断：单次运行最大 LLM 轮数。 |
| `DEFAULT_TIMEOUT_SECONDS` | `60.0` | 熔断：单次运行超时。 |
| `MAX_TOOL_OUTPUT_CHARS` | `4000` | 上下文保护：工具输出截断上限。 |
| `SERVICE_NAME` | `agent-harness-service` | 服务标识，写入日志 / Trace / 指标。 |
| `TRACE_EXPORT_PATH` | `logs/agent_traces.jsonl` | Trace 导出路径。 |
| `METRICS_EXPORT_PATH` | `logs/agent_metrics.jsonl` | 指标导出路径。 |
| `LOG_LEVEL` | `INFO` | 日志级别。 |

> ⚠️ **`OPENAI_API_KEY` 与任何真实凭据只保存在本地 `.env`** —— 该文件已被 `.gitignore` 屏蔽，绝不会被 git 跟踪。`.env.example` 只含无意义占位符（`sk-your-key-here`），不含真实值。

## 功能与用法

### 唯一受权入口

业务代码与 API 层禁止直接调用 `agents.Runner.run`，统一走 `HarnessRunner.execute()`：

```python
import asyncio
from agent_app.agents.demo_agent import order_agent  # 触发注册
from agent_app.agents.registry import AgentRegistry
from agent_app.core.context import AgentContext
from agent_app.harness.runner import HarnessRunner

async def main() -> None:
    agent = AgentRegistry.get(order_agent.name)
    ctx = AgentContext(tenant_id="shop-01", user_id="user-42")
    result = await HarnessRunner.execute(
        agent=agent,
        user_input="帮我查一下订单 ORD-10086 的当前状态",
        context=ctx,
    )
    print(result.status)      # completed | max_turns_exceeded | guardrail_tripped | timeout | error
    print(result.error)       # 成功时为 None
    print(result.metrics)     # RunMetrics：Token / 轮数 / 工具健康度
```

### Loop 保护

- `max_turns` / `timeout_seconds` 支持每次调用覆盖，默认取自配置。
- `MaxTurnsExceeded`、`InputGuardrailTripwireTriggered`、`OutputGuardrailTripwireTriggered`、`asyncio.TimeoutError` 与兜底异常均被捕获并映射为 `RunStatus`，再落盘为 `RunMetrics`。

### 工具开发

- 工具按 `@function_tool` + `@safe_tool`（顺序固定）装饰。失败转为 `[TOOL_ERROR]` 文本；输出按 `MAX_TOOL_OUTPUT_CHARS` 截断。
- 存量阻塞代码用 `call_legacy_sync` 包装，放入线程池执行，不阻塞 asyncio 事件循环。

### 护栏

`basic_safety_guardrail` 作为输入护栏示例随包提供。扩展 `BLOCKED_PATTERNS` 或按同一模式新增输出护栏；护栏触发会被 Harness 捕获并反映在 `RunMetrics.status`。

## 老项目改造接入

1. 将本仓库的 `AGENT.md`、`docs/AGENT_SPEC.md`、自带 `.agent/skills/agent-harness-architect/SKILL.md` 与 `src/agent_app/{core,observability,harness,tools/base.py}` 拷贝至老项目。
2. 唤醒 `agent-harness-architect` Skill（模式 B，老项目改造），让 AI 扫描存量代码并产出《改造映射清单》。
3. 用 `call_legacy_sync` + `@safe_tool`（绞杀者模式）零侵入包装老函数，保持旧逻辑不变；API 层加灰度开关，逐步把流量切到 `HarnessRunner.execute()`。

## 安全边界与设计原则

- **禁止裸 Loop**：绝不手写 `while True` 调大模型；业务代码绝不绕过 `HarnessRunner.execute()`。
- **异常转感知**：工具禁止抛未捕获异常炸断 Loop，失败转成结构化 `[TOOL_ERROR]` 文本供 LLM 下一轮自愈。
- **上下文保护**：所有工具返回值强制截断，超大日志 / 全表数据永不塞回上下文。
- **全链路可观测**：禁止 `print()`；日志统一走 `agent_app.observability.logger`，`trace_id` / `run_id` / `step_index` 经 `contextvars` 自动注入。
- **每次运行必有指标**：成功、超时、超步数、护栏触发、异常均产出 `RunMetrics`。
- **仓库零密钥**：凭据只从 `.env` 读取，`.env` 已 git 忽略；示例一律用无意义占位符。

## 验证与测试

```bash
uv sync --locked
uv run --locked pytest -q            # 3 个单元测试：上下文绑定/重置、截断、safe_tool 异常转感知
uv run --locked ruff check src tests # lint（ruff）
```

## FAQ

**示例 Agent 必须要有真实 API Key 吗？**
是的。`HarnessRunner.execute()` 会通过 OpenAI Agents SDK 调用配置的模型；没有 `OPENAI_API_KEY` 时会以鉴权错误结束（`RunStatus.error`）。单元测试不需要 Key。

**为什么需要 `PYTHONPATH=.:src`？**
包采用 src-layout（`src/agent_app`）。在仓库根目录直接 `python -m agent_app.main` 需要把 `src` 加入路径；或先 `uv sync` / `pip install -e ".[dev]"` 安装，即可省略该前缀。

**想换模型怎么办？**
在 `.env` 改 `DEFAULT_MODEL`，或按需构建并注册新的 `Agent`。对外提供的 Agent 必须注册到 `AgentRegistry`。

**工具执行失败会怎样？**
`@safe_tool` 捕获异常、记日志并返回 `[TOOL_ERROR] …` 文本，LLM 看到失败后下一轮自行修正；错误次数计入 `RunMetrics.tool_metrics[].errors`。

**只支持 Python 吗？**
脚手架本身是 Python（OpenAI Agents SDK）；但「Loop + Harness + 可观测性」的架构思路可迁移到任何 Agent 框架，随包 Skill 也是框架无关的工程指引。

**怎么把脚手架搬进我自己的项目？**
`python3 init_agent_scaffold.py /path/to/target` 会重新生成完整 28 文件脚手架。适合新项目起步，也方便在本地改动后一键还原本仓库。

## 路线图

- [x] SDK 原生 Loop 收口在 `HarnessRunner.execute()`，带 max-turns / timeout 熔断
- [x] 输入护栏示例 + 护栏触发状态映射
- [x] `@safe_tool` 异常转感知 + `truncate_tool_output` 上下文保护
- [x] `contextvars` 链路：`trace_id` / `run_id` / `step_index` 透传日志
- [x] `MonitorTracingProcessor` Trace/Span JSONL 导出
- [x] `RunMetrics` JSONL 导出契约（状态、轮数、Token、耗时、工具健康度）
- [x] `AgentRegistry` 统一 Agent 发现
- [x] 随包 `agent-harness-architect` Skill（新建 / 改造 / 体检三模式）
- [x] 一键脚手架生成器（`init_agent_scaffold.py`）
- [ ] 多 Agent handoff 示例（Triage + Workers）
- [ ] 输出护栏示例
- [ ] 调度监控平台适配（Kafka / Prometheus / 平台 API）

## 贡献指南

欢迎提交 Pull Request。提交前请保证以下命令全部通过：

```bash
uv sync --locked
uv run --locked pytest -q
uv run --locked ruff check src tests
```

并遵守项目自身的宪法（`AGENT.md`）：禁止裸 Loop、禁止绕过 Harness、Agent 必须注册、禁止 `print()`，绝不提交真实密钥或绝对本机路径。

## License

[MIT](./LICENSE)

## 维护者

[xsoway](https://github.com/xsoway) · <xulanzhong521@gmail.com>