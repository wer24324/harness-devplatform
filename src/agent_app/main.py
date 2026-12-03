import asyncio

from agent_app.agents.demo_agent import order_agent  # 触发注册
from agent_app.agents.registry import AgentRegistry
from agent_app.core.context import AgentContext
from agent_app.harness.runner import HarnessRunner
from agent_app.observability.logger import get_logger, setup_logging
from agent_app.observability.tracing import setup_tracing

logger = get_logger(__name__)


async def main() -> None:
    setup_logging()
    setup_tracing()

    agent = AgentRegistry.get(order_agent.name)
    ctx = AgentContext(tenant_id="shop-01", user_id="user-42")

    result = await HarnessRunner.execute(
        agent=agent,
        user_input="帮我查一下订单 ORD-10086 的当前状态",
        context=ctx,
    )
    logger.info("demo_final_result", result=result.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
