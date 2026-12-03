from agents import Agent

from agent_app.agents.registry import AgentRegistry
from agent_app.core.config import settings
from agent_app.core.context import AgentContext
from agent_app.harness.guardrails import basic_safety_guardrail
from agent_app.tools.demo_tools import query_order_tool

order_agent = AgentRegistry.register(
    Agent[AgentContext](
        name="OrderSupportAgent",
        model=settings.default_model,
        instructions=(
            "你是订单客服专家。遇到订单查询请求时，必须调用 query_order_tool 获取真实数据。"
            "如果工具返回格式错误提示，请先向用户确认或修正参数后再重试，不要编造数据。"
        ),
        tools=[query_order_tool],
        input_guardrails=[basic_safety_guardrail],
    )
)
