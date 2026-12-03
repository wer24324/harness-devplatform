from __future__ import annotations

import uuid
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any

# 全链路上下文变量：自动穿透 async 协程、Hook 与老项目同步代码
ctx_trace_id: ContextVar[str] = ContextVar("trace_id", default="")
ctx_run_id: ContextVar[str] = ContextVar("run_id", default="")
ctx_agent_name: ContextVar[str] = ContextVar("agent_name", default="")
ctx_step_index: ContextVar[int] = ContextVar("step_index", default=0)


def generate_trace_id() -> str:
    """符合 OpenAI Agents SDK 校验规范的 trace_id 格式: trace_<32位hex>"""
    return f"trace_{uuid.uuid4().hex}"


def generate_run_id() -> str:
    return f"run_{uuid.uuid4().hex[:16]}"


@dataclass
class AgentContext:
    """注入到 RunContextWrapper[AgentContext] 中的强类型业务上下文"""

    trace_id: str = field(default_factory=generate_trace_id)
    run_id: str = field(default_factory=generate_run_id)
    tenant_id: str = "default"
    user_id: str = "anonymous"
    step_index: int = 0
    extra: dict[str, Any] = field(default_factory=dict)

    def bind_contextvars(self) -> dict[str, Any]:
        """将当前上下文绑定到 contextvars，返回 tokens 供执行完毕后重置"""
        return {
            "trace_id": ctx_trace_id.set(self.trace_id),
            "run_id": ctx_run_id.set(self.run_id),
            "step_index": ctx_step_index.set(self.step_index),
        }

    @staticmethod
    def reset_contextvars(tokens: dict[str, Any]) -> None:
        ctx_trace_id.reset(tokens["trace_id"])
        ctx_run_id.reset(tokens["run_id"])
        ctx_step_index.reset(tokens["step_index"])
