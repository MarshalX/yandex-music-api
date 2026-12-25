"""Ожидание с ограничением по времени."""

import asyncio
from typing import Awaitable, TypeVar

_ResultT = TypeVar('_ResultT')


async def wait_for(awaitable: Awaitable[_ResultT], timeout: float) -> _ResultT:
    """Ждёт результат не дольше заданного времени.

    В отличие от :func:`asyncio.wait_for` в Python 3.8 и 3.9 не теряет отмену, которая совпала с готовым результатом.

    Args:
        awaitable: Корутина или задача. При отмене и по истечении времени отменяется.
        timeout: Максимальное время ожидания в секундах.

    Returns:
        Результат `awaitable`.

    Raises:
        :class:`asyncio.TimeoutError`: Если результат не получен за `timeout` секунд.
    """
    task = asyncio.ensure_future(awaitable)
    try:
        done, _ = await asyncio.wait({task}, timeout=timeout)
    except asyncio.CancelledError:
        task.add_done_callback(_forget_result)
        _ = task.cancel()
        raise

    if len(done) == 0:
        task.add_done_callback(_forget_result)
        _ = task.cancel()
        raise asyncio.TimeoutError

    return task.result()


def _forget_result(task: 'asyncio.Future[_ResultT]') -> None:
    if not task.cancelled():
        _ = task.exception()
