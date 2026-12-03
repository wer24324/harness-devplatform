from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from agent_app.core.config import settings

RunStatus = Literal[
    "completed",
    "max_turns_exceeded",
    "guardrail_tripped",
    "timeout",
    "error",
]


class ToolMetric(BaseModel):
    tool_name: str
    calls: int = 0
    errors: int = 0
    total_duration_ms: float = 0.0


class RunMetrics(BaseModel):
    """面向未来 Agent 调度监控平台的标准化执行指标契约"""

    timestamp: str = Field(
        default_factory=lambda: datetime.now(UTC).isoformat()
    )
    service: str = settings.service_name
    trace_id: str
    run_id: str
    tenant_id: str
    user_id: str
    entry_agent: str
    status: RunStatus
    turns: int = 0
    total_duration_ms: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    handoff_count: int = 0
    tool_metrics: dict[str, ToolMetric] = Field(default_factory=dict)
    error_message: str | None = None

    def export_jsonl(self) -> None:
        """默认落盘 JSONL，后续可无缝替换为上报 Kafka / Prometheus / 监控平台 API"""
        path = Path(settings.metrics_export_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(self.model_dump_json() + "\n")
