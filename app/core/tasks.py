import asyncio
import logging
from collections.abc import Coroutine
from typing import Any

logger = logging.getLogger(__name__)
tasks: set[asyncio.Task[Any]] = set()


def _on_done(task: asyncio.Task[Any]) -> None:
    tasks.discard(task)
    if task.cancelled():
        return
    error = task.exception()
    if error is not None:
        logger.error("Background task failed", exc_info=error)


def start(coro: Coroutine[Any, Any, Any]) -> None:
    task = asyncio.create_task(coro)
    tasks.add(task)
    task.add_done_callback(_on_done)
