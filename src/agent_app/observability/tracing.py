from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agents.tracing import Span, Trace, TracingProcessor, add_trace_processor

from agent_app.core.config import settings
from agent_app.observability.logger import get_logger

logger = get_logger(__name__)


class MonitorTracingProcessor(TracingProcessor):
    """接管 OpenAI Agents SDK 原生 Trace/Span，输出调度监控所需的结构化调用链"""

    def __init__(self, export_path: str = settings.trace_export_path) -> None:
        self.export_path = Path(export_path)
        self.export_path.parent.mkdir(parents=True, exist_ok=True)

    def _write_record(self, payload: dict[str, Any]) -> None:
        payload["recorded_at"] = datetime.now(UTC).isoformat()
        payload["service"] = settings.service_name
        with self.export_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False, default=str) + "\n")

    def on_trace_start(self, trace: Trace) -> None:
        self._write_record(
            {
                "event": "trace_start",
                "trace_id": trace.trace_id,
                "workflow_name": trace.name,
                "group_id": getattr(trace, "group_id", None),
                "metadata": getattr(trace, "metadata", None),
            }
        )

    def on_trace_end(self, trace: Trace) -> None:
        self._write_record(
            {
                "event": "trace_end",
                "trace_id": trace.trace_id,
                "workflow_name": trace.name,
            }
        )

    def on_span_start(self, span: Span[Any]) -> None:
        pass

    def on_span_end(self, span: Span[Any]) -> None:
        span_data = span.export() or {}
        self._write_record(
            {
                "event": "span_end",
                "trace_id": span.trace_id,
                "span_id": span.span_id,
                "parent_id": span.parent_id,
                "started_at": span.started_at,
                "ended_at": span.ended_at,
                "error": span.error,
                "data": span_data,
            }
        )

    def shutdown(self) -> None:
        logger.info("monitor_tracing_processor_shutdown")

    def force_flush(self) -> None:
        pass


_TRACING_INITIALIZED = False


def setup_tracing() -> None:
    global _TRACING_INITIALIZED
    if not _TRACING_INITIALIZED:
        add_trace_processor(MonitorTracingProcessor())
        _TRACING_INITIALIZED = True
