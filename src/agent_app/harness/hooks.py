from __future__ import annotations

import time
from typing import Any

from agents import Agent, RunContextWrapper, RunHooks, Tool

from agent_app.core.context import AgentContext, ctx_agent_name, ctx_step_index
from agent_app.observability.logger import get_logger
from agent_app.observability.metrics import ToolMetric

logger = get_logger(__name__)


class HarnessRunHooks(RunHooks[AgentContext]):
    """挂载在 Agent Loop 生命周期节点上的统一观测与计数钩子"""

    def __init__(self) -> None:
        self.turns: int = 0
        self.handoff_count: int = 0
        self.tool_metrics: dict[str, ToolMetric] = {}
        self._tool_start_times: dict[str, float] = {}

    async def on_agent_start(
        self, context: RunContextWrapper[AgentContext], agent: Agent[AgentContext]
    ) -> None:
        ctx_agent_name.set(agent.name)
        logger.info("agent_start", agent=agent.name)

    async def on_agent_end(
        self,
        context: RunContextWrapper[AgentContext],
        agent: Agent[AgentContext],
        output: Any,
    ) -> None:
        logger.info("agent_end", agent=agent.name, output_preview=str(output)[:200])

    async def on_llm_start(
        self,
        context: RunContextWrapper[AgentContext],
        agent: Agent[AgentContext],
        *args: Any,
        **kwargs: Any,
    ) -> None:
        self.turns += 1
        context.context.step_index = self.turns
        ctx_step_index.set(self.turns)
        logger.info("loop_turn_start", agent=agent.name, turn=self.turns)

    async def on_tool_start(
        self,
        context: RunContextWrapper[AgentContext],
        agent: Agent[AgentContext],
        tool: Tool,
    ) -> None:
        self._tool_start_times[tool.name] = time.perf_counter()
        logger.info("tool_start", agent=agent.name, tool=tool.name)

    async def on_tool_end(
        self,
        context: RunContextWrapper[AgentContext],
        agent: Agent[AgentContext],
        tool: Tool,
        result: Any,
    ) -> None:
        start = self._tool_start_times.pop(tool.name, time.perf_counter())
        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        result_str = result if isinstance(result, str) else str(result)
        is_error = result_str.startswith("[TOOL_ERROR]")

        metric = self.tool_metrics.setdefault(
            tool.name, ToolMetric(tool_name=tool.name)
        )
        metric.calls += 1
        metric.total_duration_ms = round(metric.total_duration_ms + duration_ms, 2)
        if is_error:
            metric.errors += 1

        logger.info(
            "tool_end",
            agent=agent.name,
            tool=tool.name,
            duration_ms=duration_ms,
            is_error=is_error,
            result_len=len(result_str),
        )

    async def on_handoff(
        self,
        context: RunContextWrapper[AgentContext],
        from_agent: Agent[AgentContext],
        to_agent: Agent[AgentContext],
    ) -> None:
        self.handoff_count += 1
        logger.info(
            "agent_handoff",
            from_agent=from_agent.name,
            to_agent=to_agent.name,
        )
