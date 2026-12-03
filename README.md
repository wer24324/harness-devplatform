<p align="center">
  <img src="https://img.shields.io/badge/agent--harness--scaffold-0.1.0-blue" alt="agent-harness-scaffold version">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="python 3.11+">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="license">
  <img src="https://img.shields.io/badge/status-stable-success" alt="status">
  <img src="https://img.shields.io/badge/bilingual-EN%20%E4%B8%AD-orange" alt="bilingual EN+ZH">
</p>

<h1 align="center">agent-harness-scaffold</h1>

<p align="center">
  <strong>Production-ready Agent scaffold: OpenAI Agents SDK + Harness exoskeleton + Agent Loop + full observability</strong>
</p>

<p align="center">
  <a href="./README.zh-CN.md">中文</a>
</p>

<p align="center">
  <b>New project · Legacy migration · Guarded loop · Traced &amp; metered</b>
</p>

---

## Table of Contents

- [What is it](#what-is-it)
- [Why](#why)
- [Core Concepts](#core-concepts)
- [Repository Structure](#repository-structure)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Features & Usage](#features--usage)
- [Legacy Code Migration](#legacy-code-migration)
- [Safety & Design Principles](#safety--design-principles)
- [Validating & Testing](#validating--testing)
- [FAQ](#faq)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Maintainer](#maintainer)

## What is it

`agent-harness-scaffold` is a production-ready scaffold for building Agent applications on the **OpenAI Agents Python SDK**. It wraps the SDK's native agent loop with a **Harness exoskeleton** (circuit breakers, guardrails, lifecycle hooks, exception fallback), and a **dispatch-monitoring observability layer** (`trace_id` / `run_id` / `step_index` propagation, structured JSON logs, trace export, and standardized `RunMetrics`).

It serves two audiences:

- **Greenfield projects** — start from this scaffold and get a guarded, observable loop from day one.
- **Legacy codebases** — adopt the out-of-the-box `call_legacy_sync` + `@safe_tool` adapters to wrap blocking business code with zero modification, and upgrade incrementally.

One command regenerates the whole scaffold (`python3 init_agent_scaffold.py`), so this repository doubles as a self-contained project generator.

> **Evidence over wiring:** every execution ends with a `RunMetrics` record on disk (status, turns, tokens, duration, tool health) — suitable for feeding a future agent dispatch-monitoring platform.

## Why

Naive agent demos work in a notebook and break in production. This scaffold replaces common shortcuts with verifiable engineering:

| Instinct (anti-pattern) | This scaffold |
|---|---|
| Hand-written `while True` LLM loop | SDK-native `Runner` loop inside `HarnessRunner.execute()` |
| Uncaught tool exceptions kill the conversation | `@safe_tool` converts failures into `[TOOL_ERROR]` text the LLM can self-heal from |
| Giant tool outputs blow up the context window | `truncate_tool_output` caps every tool result |
| Frankensteined logging / prints everywhere | One `trace_id` / `run_id` / `step_index` chain via `contextvars`, injected into every log line |
| "It worked once" | `RunMetrics` + trace JSONL are recorded on every run, success or failure |
| Rewrite legacy code to fit a new framework | Strangler-fig migration: wrap sync code with `call_legacy_sync` + `@safe_tool`, keep old behavior untouched |

**One-liner:** the hard problems of Agent engineering — loop stability, context safety, observability, and legacy adoption — are already solved, so you ship business logic, not infrastructure.

## Core Concepts

- **SDK-native Agent Loop (execution engine).** The OpenAI Agents SDK `Runner` drives the multi-turn state machine (`think → call tool → get result → think again`). No hand-written loops.
- **Harness exoskeleton (control layer).** `agent_app.harness` injects circuit breakers (`max_turns`, `timeout`), risk guardrails (`Guardrails`), lifecycle hooks (`HarnessRunHooks`), and exception fallback around the `Runner`.
- **Observability base (dispatch-monitoring layer).** `contextvars` + `structlog` + `MonitorTracingProcessor` + `RunMetrics` turn every non-deterministic inference into traceable, alertable, evaluable structured data.
- **Full-chain ID contract.** `trace_id` (`trace_<32 hex>`) spans a user request; `run_id` identifies one `HarnessRunner.execute`; `step_index` counts LLM turns; `span_id` comes from the SDK for per-step timing.
- **Registered agents.** Every service-facing agent is registered in `AgentRegistry`, giving a future dispatch platform unified discovery and routing.

## Repository Structure

```text
agent-harness-scaffold/
├── AGENT.md                                # AI collaboration constitution (auto-loaded at repo root)
├── pyproject.toml                          # deps, build (hatchling) & pytest config
├── LICENSE                                 # MIT
├── .gitignore                              # env / caches / build artifacts excluded
├── .gitattributes                          # LF line endings
├── .env.example                            # all config keys, no real secrets
├── init_agent_scaffold.py                  # regenerates the full 28-file scaffold into any dir
├── docs/
│   └── AGENT_SPEC.md                       # architecture spec & observability data contract
├── .agent/
│   └── skills/
│       └── agent-harness-architect/SKILL.md  # guided skill for new-build / legacy migration
├── legacy_code_example.py                  # sample legacy sync code (zero-modification reuse)
├── src/
│   └── agent_app/
│       ├── core/                           # Settings + contextvars-laced AgentContext
│       ├── observability/                  # structlog JSON, TracingProcessor, RunMetrics
│       ├── harness/                        # HarnessRunner, RunHooks, Guardrails
│       ├── tools/                          # @safe_tool, truncation, legacy adapter
│       ├── agents/                         # AgentRegistry + demo order agent
│       └── main.py                         # demo entry point
└── tests/
    └── unit/
        └── test_tools_and_context.py       # unit tests (3 cases)
```

| Path | Responsibility |
|---|---|
| `AGENT.md` | Project constitution: architecture iron rules (no bare loops, no bypassing the Harness, agents must register), tool-dev rules, observability red lines. |
| `init_agent_scaffold.py` | Standalone generator. Emits all 28 files (including its own) into a target directory. |
| `src/agent_app/core/config.py` | Pydantic-settings `Settings`, loaded from `.env` with sane defaults. |
| `src/agent_app/core/context.py` | `AgentContext` dataclass + `contextvars` bind/reset; `trace_id` / `run_id` generators. |
| `src/agent_app/harness/runner.py` | `HarnessRunner.execute()` — the single sanctioned entry point: timeout, max-turns, guardrail/exception handling, trace + metrics export. |
| `src/agent_app/harness/hooks.py` | `HarnessRunHooks` — turn counting, tool timing/error accumulation, handoff counting. |
| `src/agent_app/harness/guardrails.py` | `basic_safety_guardrail` — blocks injection / high-risk patterns via `BLOCKED_PATTERNS`. |
| `src/agent_app/tools/base.py` | `@safe_tool` (error→`[TOOL_ERROR]`, truncation), `truncate_tool_output`, `call_legacy_sync`. |
| `src/agent_app/observability/metrics.py` | `RunMetrics` Pydantic contract, exported as JSONL. |
| `src/agent_app/observability/tracing.py` | `MonitorTracingProcessor` — SDK trace/span events to JSONL. |
| `src/agent_app/observability/logger.py` | structlog JSON logging with automatic context injection. |
| `src/agent_app/agents/registry.py` | `AgentRegistry` — register/get/list agents. |

## Quick Start

**Requirements:** Python ≥ 3.11, [uv](https://docs.astral.sh/uv/) (or pip).

**1. Sync dependencies**

```bash
uv sync
# or: pip install -e ".[dev]"
```

**2. Configure environment**

```bash
cp .env.example .env
# edit .env and set OPENAI_API_KEY
```

**3. Run the demo agent**

```bash
PYTHONPATH=.:src python -m agent_app.main
```

**4. Inspect the observability output**

- Console: structured JSON logs with `trace_id` / `run_id` / `step_index`.
- `logs/agent_traces.jsonl`: full trace & span records.
- `logs/agent_metrics.jsonl`: one `RunMetrics` line per execution — status, turns, tokens, duration, tool health.

**Run the tests**

```bash
uv run --locked pytest -q
# → 3 passed
```

## Configuration

All settings live in `.env` (see `.env.example`). Missing keys fall back to defaults in `src/agent_app/core/config.py`.

| Key | Default | Meaning |
|---|---|---|
| `OPENAI_API_KEY` | — | OpenAI API key. **Required** to run the demo agent. |
| `DEFAULT_MODEL` | `gpt-4.1-mini` | Model used by the demo agent. |
| `DEFAULT_MAX_TURNS` | `10` | Circuit breaker: max LLM turns per run. |
| `DEFAULT_TIMEOUT_SECONDS` | `60.0` | Circuit breaker: per-run timeout. |
| `MAX_TOOL_OUTPUT_CHARS` | `4000` | Context protection: tool output truncation limit. |
| `SERVICE_NAME` | `agent-harness-service` | Service identity stamped into logs/traces/metrics. |
| `TRACE_EXPORT_PATH` | `logs/agent_traces.jsonl` | Trace export target. |
| `METRICS_EXPORT_PATH` | `logs/agent_metrics.jsonl` | Metrics export target. |
| `LOG_LEVEL` | `INFO` | Logging level. |

> ⚠️ **`OPENAI_API_KEY` and any real credentials live only in your local `.env`** — that file is excluded by `.gitignore` and never tracked. `.env.example` contains placeholders only (`sk-your-key-here`), never real values.

## Features & Usage

### The single entry point

Business code and API layers never call `agents.Runner.run` directly — they call `HarnessRunner.execute()`:

```python
import asyncio
from agent_app.agents.demo_agent import order_agent  # registers the agent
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
    print(result.error)       # None on success
    print(result.metrics)     # RunMetrics with tokens / turns / tool health
```

### Loop protection

- `max_turns` / `timeout_seconds` can be overridden per call; both have defaults from settings.
- `MaxTurnsExceeded`, `InputGuardrailTripwireTriggered`, `OutputGuardrailTripwireTriggered`, `asyncio.TimeoutError`, and unexpected exceptions are all caught and mapped to a `RunStatus`, then exported as `RunMetrics`.

### Tool development

- Decorate tools with `@function_tool` + `@safe_tool` (in that order). Failures become `[TOOL_ERROR]` text; output is truncated to `MAX_TOOL_OUTPUT_CHARS`.
- Wrap blocking legacy code with `call_legacy_sync` so it runs in a thread pool without stalling the event loop.

### Guardrails

`basic_safety_guardrail` ships as an input guardrail demo. Extend `BLOCKED_PATTERNS` or add output guardrails following the same pattern; trips are captured by the Harness and surfaced in `RunMetrics.status`.

## Legacy Code Migration

1. Copy `AGENT.md`, `docs/AGENT_SPEC.md`, the bundled `.agent/skills/agent-harness-architect/SKILL.md`, and `src/agent_app/{core,observability,harness,tools/base.py}` into the legacy repo.
2. Invoke the `agent-harness-architect` skill (Mode B — legacy refactor) and let it produce a change-mapping list.
3. Wrap legacy sync/async functions with `call_legacy_sync` + `@safe_tool` (strangler-fig pattern), keep old behavior intact; add a gray-release switch at the API layer to route traffic through `HarnessRunner.execute()` gradually.

## Safety & Design Principles

- **No bare loops.** Never hand-write `while True` LLM calls; never bypass `HarnessRunner.execute()` from business code.
- **Error-to-perception.** Tools must not crash the loop — failures are surfaced as structured `[TOOL_ERROR]` text so the LLM can self-correct next turn.
- **Context protection.** Every tool result is truncated; giant logs / full-table dumps never re-enter the context.
- **Full-chain traceability.** `print()` is banned; all logging goes through `agent_app.observability.logger`, with `trace_id`/`run_id`/`step_index` auto-injected via `contextvars`.
- **Metrics on every run.** Success, timeout, max-turns, guardrail trips, and errors all produce a `RunMetrics` record.
- **No secrets in the repo.** Credentials are read from `.env` only; `.env` is git-ignored; examples carry meaningless placeholders.

## Validating & Testing

```bash
uv sync --locked
uv run --locked pytest -q        # 3 unit tests: context bind/reset, truncation, safe-tool error→perception
uv run --locked ruff check src tests   # lint (ruff)
```

## FAQ

**Does the demo need a real API key?**
Yes — `HarnessRunner.execute()` calls the configured model via the OpenAI Agents SDK. Without `OPENAI_API_KEY`, the run fails with an authentication error (surfaced as `RunStatus.error`). Unit tests don't need a key.

**Why is `PYTHONPATH=.:src` needed?**
The package lives in `src/agent_app` (src-layout). Running `python -m agent_app.main` from the repo root needs `src` on the path; or install with `uv sync` / `pip install -e ".[dev]"` and drop the prefix.

**Can I change the model?**
Yes — via `DEFAULT_MODEL` in `.env`, or per-run by building a different `Agent` and registering it. Anything served to users must be registered in `AgentRegistry`.

**What happens when a tool fails?**
`@safe_tool` catches it, logs it, and returns `[TOOL_ERROR] …` text; the LLM sees the failure and corrects in the next turn. Metered in `RunMetrics.tool_metrics[].errors`.

**Is this only for Python?**
The scaffold is Python (OpenAI Agents SDK). The architecture (loop + harness + observability) translates to any agent framework; the bundled skill is framework-agnostic guidance.

**How do I get the scaffold into my own project?**
`python3 init_agent_scaffold.py /path/to/target` regenerates the complete 28-file scaffold. Useful for greenfield projects and for restoring this repo after local edits.

## Roadmap

- [x] SDK-native loop inside `HarnessRunner.execute()` with max-turns / timeout circuit breakers
- [x] Input guardrail demo + guardrail-trip status mapping
- [x] `@safe_tool` error-to-perception + `truncate_tool_output` context protection
- [x] `contextvars` trace chain: `trace_id` / `run_id` / `step_index` in logs
- [x] `MonitorTracingProcessor` trace/span JSONL export
- [x] `RunMetrics` JSONL export contract (status, turns, tokens, duration, tool health)
- [x] `AgentRegistry` unified agent discovery
- [x] Bundled `agent-harness-architect` skill (greenfield / legacy / audit modes)
- [x] One-command scaffold generator (`init_agent_scaffold.py`)
- [ ] Multi-agent handoff demo (triage + workers)
- [ ] Output guardrail demo
- [ ] Dispatch-monitoring platform adapters (Kafka / Prometheus / vendor API)

## Contributing

Pull requests welcome. Before opening one, keep the suite green:

```bash
uv sync --locked
uv run --locked pytest -q
uv run --locked ruff check src tests
```

Follow the project's own constitution (`AGENT.md`): no bare loops, no bypassing the Harness, agents must register, no `print()`, and never commit real secrets or absolute local paths.

## License

[MIT](./LICENSE)

## Maintainer

[xsoway](https://github.com/xsoway) · <xulanzhong521@gmail.com>