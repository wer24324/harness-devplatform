from __future__ import annotations

import asyncio
import time
from typing import Any

from agents import Agent, RunConfig, Runner
from agents.exceptions import (
    InputGuardrailTripwireTriggered,
    MaxTurnsExceeded,
    OutputGuardrailTripwireTriggered,
)
from agents.tracing import trace
from pydantic import BaseModel

from agent_app.core.config import settings
from agent_app.core.context import AgentContext
from agent_app.harness.hooks import HarnessRunHooks
from agent_app.observability.logger import get_logger
from agent_app.observability.metrics import RunMetrics, RunStatus

logger = get_logger(__name__)


class HarnessRunResult(BaseModel):
    """统一对外返回结构，业务层与 API 层只需消费此对象"""

    status: RunStatus
    output: Any = None
    trace_id: str
    run_id: str
    metrics: RunMetrics
    error: str | None = None


class HarnessRunner:
    """Agent Loop 统一调度外骨骼：收口超时、熔断、Trace、指标上报与异常兜底

    支持普通 `Agent` 与 `SandboxAgent`（通过 `run_config=RunConfig(sandbox=SandboxRunConfig(...))` 启用沙箱执行）。
    """

    @staticmethod
    async def execute(
        agent: Agent[AgentContext],
        user_input: str,
        context: AgentContext | None = None,
        *,
        max_turns: int | None = None,
        timeout_seconds: float | None = None,
        workflow_name: str | None = None,
        run_config: RunConfig | None = None,
    ) -> HarnessRunResult:
        ctx = context or AgentContext()
        tokens = ctx.bind_contextvars()
        hooks = HarnessRunHooks()
        start_time = time.perf_counter()

        effective_max_turns = max_turns or settings.default_max_turns
        effective_timeout = timeout_seconds or settings.default_timeout_seconds
        wf_name = workflow_name or f"workflow:{agent.name}"

        status: RunStatus = "completed"
        final_output: Any = None
        error_msg: str | None = None
        input_tokens = output_tokens = total_tokens = 0

        logger.info(
            "harness_run_start",
            entry_agent=agent.name,
            max_turns=effective_max_turns,
            timeout_seconds=effective_timeout,
            sandbox_enabled=bool(run_config and run_config.sandbox is not None),
        )

        try:
            with trace(
                workflow_name=wf_name,
                trace_id=ctx.trace_id,
                metadata={
                    "run_id": ctx.run_id,
                    "tenant_id": ctx.tenant_id,
                    "user_id": ctx.user_id,
                },
            ):
                run_result = await asyncio.wait_for(
                    Runner.run(
                        starting_agent=agent,
                        input=user_input,
                        context=ctx,
                        max_turns=effective_max_turns,
                        hooks=hooks,
                        run_config=run_config,
                    ),
                    timeout=effective_timeout,
                )
                final_output = run_result.final_output

                for resp in getattr(run_result, "raw_responses", []):
                    usage = getattr(resp, "usage", None)
                    if usage:
                        input_tokens += getattr(usage, "input_tokens", 0) or 0
                        output_tokens += getattr(usage, "output_tokens", 0) or 0
                        total_tokens += getattr(usage, "total_tokens", 0) or 0

        except MaxTurnsExceeded as exc:
            status = "max_turns_exceeded"
            error_msg = f"超出最大推理轮数 ({effective_max_turns}): {exc}"
            logger.warning("harness_max_turns_exceeded", error=error_msg)
        except (
            InputGuardrailTripwireTriggered,
            OutputGuardrailTripwireTriggered,
        ) as exc:
            status = "guardrail_tripped"
            error_msg = f"触发安全护栏拦截: {exc}"
            logger.warning("harness_guardrail_tripped", error=error_msg)
        except TimeoutError:
            status = "timeout"
            error_msg = f"Agent 执行超时 ({effective_timeout}s)"
            logger.error("harness_timeout", error=error_msg)
        except Exception as exc:
            status = "error"
            error_msg = f"{type(exc).__name__}: {exc}"
            logger.exception("harness_unexpected_error")
        finally:
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            metrics = RunMetrics(
                trace_id=ctx.trace_id,
                run_id=ctx.run_id,
                tenant_id=ctx.tenant_id,
                user_id=ctx.user_id,
                entry_agent=agent.name,
                status=status,
                turns=hooks.turns,
                total_duration_ms=duration_ms,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                handoff_count=hooks.handoff_count,
                tool_metrics=hooks.tool_metrics,
                error_message=error_msg,
            )
            metrics.export_jsonl()
            logger.info(
                "harness_run_finish",
                status=status,
                turns=metrics.turns,
                duration_ms=duration_ms,
                total_tokens=total_tokens,
            )
            AgentContext.reset_contextvars(tokens)

        return HarnessRunResult(
            status=status,
            output=final_output,
            trace_id=ctx.trace_id,
            run_id=ctx.run_id,
            metrics=metrics,
            error=error_msg,
        )
