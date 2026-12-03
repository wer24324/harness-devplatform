import pytest

from agent_app.core.context import AgentContext, ctx_trace_id
from agent_app.tools.base import call_legacy_sync, safe_tool, truncate_tool_output
from legacy_code_example import legacy_query_order_status


def test_context_bind_and_reset():
    ctx = AgentContext(tenant_id="t1", user_id="u1")
    assert ctx.trace_id.startswith("trace_")
    assert len(ctx.trace_id) == len("trace_") + 32

    tokens = ctx.bind_contextvars()
    assert ctx_trace_id.get() == ctx.trace_id
    AgentContext.reset_contextvars(tokens)
    assert ctx_trace_id.get() == ""


def test_truncate_tool_output():
    long_text = "a" * 500
    truncated = truncate_tool_output(long_text, max_chars=100)
    assert len(truncated) < 200
    assert "已截断" in truncated


@pytest.mark.asyncio
async def test_safe_tool_error_to_perception():
    @safe_tool
    async def failing_tool(order_id: str) -> dict:
        return await call_legacy_sync(legacy_query_order_status, order_id)

    err_result = await failing_tool("BAD-123")
    assert err_result.startswith("[TOOL_ERROR]")
    assert "ORD-" in err_result

    ok_result = await failing_tool("ORD-10086")
    assert "SHIPPED" in ok_result
