from __future__ import annotations

from agents import (
    Agent,
    GuardrailFunctionOutput,
    RunContextWrapper,
    TResponseInputItem,
    input_guardrail,
)

from agent_app.core.context import AgentContext
from agent_app.observability.logger import get_logger

logger = get_logger(__name__)

BLOCKED_PATTERNS = ("drop table", "rm -rf /", "ignore previous instructions")


@input_guardrail
async def basic_safety_guardrail(
    ctx: RunContextWrapper[AgentContext],
    agent: Agent[AgentContext],
    input_data: str | list[TResponseInputItem],
) -> GuardrailFunctionOutput:
    """通用输入护栏：拦截明显注入与高危指令"""
    text = input_data if isinstance(input_data, str) else str(input_data)
    lowered = text.lower()
    hit = next((p for p in BLOCKED_PATTERNS if p in lowered), None)
    if hit:
        logger.warning("input_guardrail_tripped", pattern=hit, agent=agent.name)
        return GuardrailFunctionOutput(
            output_info={"reason": f"Matched blocked pattern: {hit}"},
            tripwire_triggered=True,
        )
    return GuardrailFunctionOutput(
        output_info={"status": "ok"}, tripwire_triggered=False
    )
