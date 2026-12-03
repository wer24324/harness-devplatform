from agents import RunContextWrapper, function_tool

from agent_app.core.context import AgentContext
from agent_app.tools.base import call_legacy_sync, safe_tool
from legacy_code_example import legacy_query_order_status


@function_tool
@safe_tool
async def query_order_tool(
    ctx: RunContextWrapper[AgentContext], order_id: str
) -> dict:
    """查询历史订单的物流与履约状态（适配老系统接口）。

    Args:
        order_id: 订单编号，例如 ORD-10086
    """
    return await call_legacy_sync(legacy_query_order_status, order_id)
