"""最小 Sandbox 示例：通过 HarnessRunner 调度 SandboxAgent 完成 API 测试自愈。

运行前需配置 OPENAI_API_KEY：
    uv run python examples/sandbox_api_self_heal/run_self_heal.py
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from agent_app.agents.registry import AgentRegistry
from agent_app.agents.sandbox_api_test_agent import (
    build_local_sandbox_run_config,
    create_api_test_healer_agent,
)
from agent_app.core.context import AgentContext
from agent_app.harness.runner import HarnessRunner
from agent_app.observability.logger import get_logger, setup_logging
from agent_app.observability.tracing import setup_tracing

logger = get_logger(__name__)


async def main() -> None:
    setup_logging()
    setup_tracing()

    sample_dir = Path(__file__).resolve().parent
    agent = AgentRegistry.register(create_api_test_healer_agent(sample_dir))
    run_config = build_local_sandbox_run_config(cwd="tests")
    ctx = AgentContext(tenant_id="qa-lab", user_id="qa-01")

    result = await HarnessRunner.execute(
        agent=agent,
        user_input="运行当前测试目录下的 pytest，定位失败原因并修复过时的测试用例，确保全部通过。",
        context=ctx,
        max_turns=12,
        timeout_seconds=120.0,
        run_config=run_config,
    )
    logger.info("sandbox_self_heal_finished", result=result.model_dump())
    print(f"Status: {result.status}")
    print(f"Output:\n{result.output}")


if __name__ == "__main__":
    asyncio.run(main())
