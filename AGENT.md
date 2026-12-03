# AGENT.md — 项目架构与 AI 协作规范

本项目基于 **OpenAI Agents Python SDK + Harness 外骨骼 + Agent Loop** 构建，并内置面向调度监控的全链路可观测性。所有新建功能与老项目重构必须严格遵守以下规范：

## 1. 架构铁律（不可违背）
- **禁止手写裸 Loop**：禁止直接调用 `openai.chat.completions.create` 手写 `while True` 循环。
- **禁止绕过 Harness**：业务代码与 API 入口禁止直接调用 `agents.Runner.run`，必须统一通过 `agent_app.harness.runner.HarnessRunner.execute()` 调度。
- **Agent 必须注册**：所有对外提供服务的 Agent 必须注册到 `agent_app.agents.registry.AgentRegistry`，便于调度监控平台统一管理。

## 2. 工具开发与老项目改造规范
- **异常转感知**：Tool 执行失败时，禁止直接抛出未捕获异常炸断 Agent Loop；必须使用 `tools/base.py` 中的 `@safe_tool` 捕获异常并返回 `[TOOL_ERROR]` 结构化错误提示，让 LLM 在下一轮 Loop 中自我修正。
- **上下文保护**：任何 Tool 返回的文本必须经过长度截断（默认受 `settings.max_tool_output_chars` 限制），严禁将超大日志/数据库全表直接塞回上下文。
- **老代码渐进式改造**：优先采用“绞杀者模式”，通过 `call_legacy_sync` + `@safe_tool` 将老项目中的同步/异步服务、脚本包装为 `@function_tool`，不破坏原有稳定逻辑。

## 3. 可观测性与监控红线
- **禁止使用 `print()`**：统一使用 `agent_app.observability.logger.get_logger(__name__)`。
- **全链路透传**：所有入口必须初始化或透传 `trace_id`（格式 `trace_<32位hex>`）与 `run_id`，底层通过 `contextvars` 自动注入日志与 Trace。
- **指标必产出**：每次执行结束后，`HarnessRunner` 必须产出标准 `RunMetrics`（状态、步数、Token、耗时、工具健康度），供调度监控消费。
