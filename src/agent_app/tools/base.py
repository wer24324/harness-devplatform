from __future__ import annotations

import asyncio
import functools
import inspect
import json
from collections.abc import Callable
from typing import Any

from agent_app.core.config import settings
from agent_app.observability.logger import get_logger

logger = get_logger(__name__)


def truncate_tool_output(
    raw: Any, max_chars: int = settings.max_tool_output_chars
) -> str:
    """防止工具返回超大文本撑爆 LLM 上下文窗口"""
    text = (
        raw
        if isinstance(raw, str)
        else json.dumps(raw, ensure_ascii=False, default=str)
    )
    if len(text) <= max_chars:
        return text
    omitted = len(text) - max_chars
    return f"{text[:max_chars]}\n\n...[已截断，省略 {omitted} 字符；如需更多请缩小查询范围]"


def safe_tool(fn: Callable[..., Any]) -> Callable[..., Any]:
    """
    核心装饰器：
    1. 将异常转换为 LLM 可感知的 [TOOL_ERROR] 文本，不炸断 Agent Loop，实现自愈。
    2. 自动截断超长输出。
    注意：使用时放在 @function_tool 下面，即：
        @function_tool
        @safe_tool
        async def my_tool(...): ...
    """
    if inspect.iscoroutinefunction(fn):

        @functools.wraps(fn)
        async def async_wrapper(*args: Any, **kwargs: Any) -> str:
            try:
                res = await fn(*args, **kwargs)
                return truncate_tool_output(res)
            except Exception as exc:  # noqa: BLE001 —— 兜底：任何异常都必须转为 LLM 可感知文本，不得炸断 Loop
                logger.warning("tool_execution_error", tool=fn.__name__, error=str(exc))
                return (
                    f"[TOOL_ERROR] 工具 `{fn.__name__}` 执行失败: "
                    f"{type(exc).__name__}: {exc}。请检查参数或尝试其他方案。"
                )

        return async_wrapper

    @functools.wraps(fn)
    def sync_wrapper(*args: Any, **kwargs: Any) -> str:
        try:
            res = fn(*args, **kwargs)
            return truncate_tool_output(res)
        except Exception as exc:  # noqa: BLE001 —— 兜底：任何异常都必须转为 LLM 可感知文本，不得炸断 Loop
            logger.warning("tool_execution_error", tool=fn.__name__, error=str(exc))
            return (
                f"[TOOL_ERROR] 工具 `{fn.__name__}` 执行失败: "
                f"{type(exc).__name__}: {exc}。请检查参数或尝试其他方案。"
            )

    return sync_wrapper


async def call_legacy_sync(fn: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """
    老项目改造专用适配器：
    把老项目中阻塞式的同步 DB/HTTP/脚本函数放到线程池执行，
    防止阻塞 asyncio 事件循环，同时自动保留 contextvars 中的 trace_id。
    """
    return await asyncio.to_thread(fn, *args, **kwargs)
