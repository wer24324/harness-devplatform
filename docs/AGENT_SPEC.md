# Agent Harness 架构与观测性数据契约（AGENT_SPEC）

## 1. 核心架构理念：SDK 原生 Loop + 自研 Harness 外骨骼

- **Agent Loop（执行引擎）**：由 OpenAI Agents SDK 的 `Runner` 驱动，负责 `思考 → 调用工具 → 获得结果 → 再次思考` 的多轮状态转移。
- **Harness（外骨骼控制层）**：由 `agent_app.harness` 实现，围绕 `Runner` 注入熔断（`max_turns` / `timeout`）、风控护栏（`Guardrails`）、生命周期钩子（`HarnessRunHooks`）与异常兜底。
- **Observability（调度监控底座）**：通过 `contextvars` + `structlog` + `MonitorTracingProcessor` + `RunMetrics`，将每次非确定性推理转化为可追踪、可告警、可评测的结构化数据。

## 2. 全链路标识规范

| 字段 | 格式示例 | 生命周期 | 用途 |
| :--- | :--- | :--- | :--- |
| `trace_id` | `trace_9f8e7d...` (32位hex) | 单次用户请求全链路 | 串联网关、多 Agent、LLM 与工具调用 |
| `run_id` | `run_a1b2c3...` (16位hex) | 单次 `HarnessRunner.execute` | 区分同一请求下的多次子 Loop 或重试 |
| `span_id` | SDK 自动生成 | 单次 LLM / Tool / Handoff | 定位单步耗时与报错节点 |
| `step_index` | `1, 2, 3...` | 每轮 LLM 调用自增 | 监控死循环与低效多轮推理 |

## 3. 调度监控 Metrics 契约（`RunMetrics`）

每次 `HarnessRunner.execute()` 结束后（无论成功、超时、超步数或触发护栏），均会落盘/上报一条 JSON 记录：

- **身份维度**：`service`, `trace_id`, `run_id`, `tenant_id`, `user_id`, `entry_agent`
- **结果维度**：`status` (`completed` | `max_turns_exceeded` | `guardrail_tripped` | `timeout` | `error`), `error_message`
- **效率与成本维度**：`turns`, `total_duration_ms`, `input_tokens`, `output_tokens`, `total_tokens`, `handoff_count`
- **工具健康度维度**：`tool_metrics[tool_name]` 包含 `calls`, `errors`, `total_duration_ms`
