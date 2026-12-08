"""Concurrency helpers used by the async source. ``_sync_helpers`` has the same names for sync code."""

from __future__ import annotations

import asyncio
import inspect
from typing import Any, AsyncIterator, Awaitable, Callable, Iterable, List, Optional, TypeVar

T = TypeVar("T")


async def maybe_await(value: Any) -> Any:
    """Await ``value`` if it is awaitable (lets callbacks be plain or ``async`` functions)."""
    if inspect.isawaitable(value):
        return await value
    return value


async def sleep(seconds: float) -> None:
    await asyncio.sleep(seconds)


async def gather_limited(funcs: Iterable[Callable[[], Awaitable[T]]], limit: int) -> List[T]:
    """Run zero-argument coroutine functions with at most ``limit`` in flight; results in order."""
    sem = asyncio.Semaphore(max(1, limit))

    async def run(f: Callable[[], Awaitable[T]]) -> T:
        async with sem:
            return await f()

    return list(await asyncio.gather(*(run(f) for f in funcs)))


async def iterate(source: Any) -> AsyncIterator[Any]:
    """Iterate a sync or async iterable from async code."""
    if hasattr(source, "__aiter__"):
        async for item in source:
            yield item
    else:
        for item in source:
            yield item


async def read_chunk(fileobj: Any, size: int) -> bytes:
    """Read from a sync or async file object."""
    data = fileobj.read(size)
    if inspect.isawaitable(data):
        data = await data
    return data


def run_in_thread(func: Callable[..., T], *args: Any) -> Awaitable[T]:
    """Run blocking work (local disk I/O, tar building) without blocking the event loop."""
    return asyncio.to_thread(func, *args)


class Background:
    """A task running a coroutine function in the background; ``await stop()`` cancels it."""

    def __init__(self, fn: Callable[[], Awaitable[Any]]) -> None:
        self._task = asyncio.ensure_future(fn())

    async def stop(self) -> None:
        self._task.cancel()
        try:
            await self._task
        except (asyncio.CancelledError, Exception):
            pass

    async def join(self, timeout: Optional[float] = None) -> None:
        try:
            await asyncio.wait_for(asyncio.shield(self._task), timeout)
        except (asyncio.TimeoutError, asyncio.CancelledError, Exception):
            pass

    @property
    def running(self) -> bool:
        return not self._task.done()


def new_lock() -> asyncio.Lock:
    return asyncio.Lock()


async def ws_recv(ws: Any, timeout: Optional[float]) -> Any:
    """Receive one WebSocket message; raises the built-in ``TimeoutError`` after ``timeout`` seconds."""
    return await ws.recv(timeout=timeout)
