from __future__ import annotations

from pathlib import Path

from agents import RunConfig
from agents.sandbox import Manifest, SandboxAgent, SandboxRunConfig
from agents.sandbox.entries import LocalDir
from agents.sandbox.sandboxes.unix_local import UnixLocalSandboxClient

from agent_app.core.config import settings
from agent_app.core.context import AgentContext
from agent_app.harness.guardrails import basic_safety_guardrail


def create_api_test_healer_agent(
    test_workspace: Path | str,
    *,
    model: str | None = None,
) -> SandboxAgent[AgentContext]:
    """构建具备工作区读写与命令执行能力的 API 自动化测试自愈 SandboxAgent。"""
    workspace_path = Path(test_workspace).resolve()
    return SandboxAgent[AgentContext](
        name="ApiTestSelfHealerAgent",
        model=model or settings.default_model,
        instructions=(
            "你是 API 自动化测试自愈专家。工作区中的 `tests/` 目录包含待验证的接口代码与 pytest 用例。\n"
            "请按以下闭环执行：\n"
            "1. 使用 shell 运行 `pytest -v` 检查当前测试状态；\n"
            "2. 若测试失败，阅读相关被测代码与测试文件，判断是测试断言过时还是接口实现缺陷；\n"
            "3. 若为测试用例与最新接口契约不一致，使用 apply_patch 修复测试文件；\n"
            "4. 再次运行 `pytest -v` 验证全部通过，并输出根因与修改摘要。"
        ),
        default_manifest=Manifest(
            entries={
                "tests": LocalDir(src=workspace_path),
            }
        ),
        input_guardrails=[basic_safety_guardrail],
    )


def build_local_sandbox_run_config(cwd: str = "tests") -> RunConfig:
    """构建本地调试用的 Sandbox RunConfig（生产环境可无缝切换为 DockerSandboxClient）。"""
    return RunConfig(
        sandbox=SandboxRunConfig(
            client=UnixLocalSandboxClient(),
            cwd=cwd,
        )
    )
