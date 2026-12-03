from __future__ import annotations

import logging
import sys
from typing import Any

import structlog

from agent_app.core.config import settings
from agent_app.core.context import (
    ctx_agent_name,
    ctx_run_id,
    ctx_step_index,
    ctx_trace_id,
)


def _inject_agent_context(
    _: Any, __: str, event_dict: dict[str, Any]
) -> dict[str, Any]:
    """每条日志自动注入 trace_id / run_id / agent_name / step_index"""
    event_dict.setdefault("service", settings.service_name)
    if trace_id := ctx_trace_id.get():
        event_dict["trace_id"] = trace_id
    if run_id := ctx_run_id.get():
        event_dict["run_id"] = run_id
    if agent_name := ctx_agent_name.get():
        event_dict["agent_name"] = agent_name
    event_dict["step_index"] = ctx_step_index.get()
    return event_dict


def setup_logging() -> None:
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
    )
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.add_log_level,
            _inject_agent_context,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(ensure_ascii=False),
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    return structlog.get_logger(name)
