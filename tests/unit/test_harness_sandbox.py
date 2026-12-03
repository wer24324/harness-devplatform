from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from agents import RunConfig
from agents.sandbox import SandboxAgent, SandboxRunConfig
from agents.sandbox.sandboxes.unix_local import UnixLocalSandboxClient

from agent_app.agents.registry import AgentRegistry
from agent_app.agents.sandbox_api_test_agent import (
    build_local_sandbox_run_config,
    create_api_test_healer_agent,
)
from agent_app.core.context import AgentContext
from agent_app.harness.hooks import HarnessRunHooks
from agent_app.harness.runner import HarnessRunner


def test_create_api_test_healer_agent_and_registry(tmp_path: Path):
    agent = create_api_test_healer_agent(tmp_path)
    assert isinstance(agent, SandboxAgent)
    assert agent.default_manifest is not None
    assert "tests" in agent.default_manifest.entries

    registered = AgentRegistry.register(agent)
    assert AgentRegistry.get(agent.name) is registered

    run_config = build_local_sandbox_run_config(cwd="tests")
    assert isinstance(run_config, RunConfig)
    assert isinstance(run_config.sandbox, SandboxRunConfig)
    assert isinstance(run_config.sandbox.client, UnixLocalSandboxClient)
    assert run_config.sandbox.cwd == "tests"


@pytest.mark.asyncio
async def test_harness_runner_passes_run_config(tmp_path: Path):
    agent = create_api_test_healer_agent(tmp_path)
    run_config = build_local_sandbox_run_config(cwd="tests")
    ctx = AgentContext(tenant_id="qa-t1", user_id="qa-u1")

    fake_result = SimpleNamespace(
        final_output="pytest 全部通过",
        raw_responses=[
            SimpleNamespace(
                usage=SimpleNamespace(input_tokens=10, output_tokens=5, total_tokens=15)
            )
        ],
    )

    with patch(
        "agent_app.harness.runner.Runner.run", new_callable=AsyncMock, return_value=fake_result
    ) as mock_run:
        res = await HarnessRunner.execute(
            agent=agent,
            user_input="run pytest",
            context=ctx,
            run_config=run_config,
        )

    assert res.status == "completed"
    assert res.output == "pytest 全部通过"
    assert res.metrics.total_tokens == 15
    assert mock_run.await_count == 1
    assert mock_run.await_args.kwargs["run_config"] is run_config


@pytest.mark.asyncio
async def test_harness_hooks_on_tool_end_handles_non_string():
    hooks = HarnessRunHooks()
    ctx = AgentContext()
    wrapper = SimpleNamespace(context=ctx)
    agent = SimpleNamespace(name="TestAgent")
    tool = SimpleNamespace(name="exec_command")

    await hooks.on_tool_start(wrapper, agent, tool)  # type: ignore[arg-type]
    await hooks.on_tool_end(wrapper, agent, tool, {"exit_code": 0})  # type: ignore[arg-type]

    assert hooks.tool_metrics["exec_command"].calls == 1
    assert hooks.tool_metrics["exec_command"].errors == 0
