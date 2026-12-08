"""Sync counterparts of ``_async_helpers`` (same names), used by the generated ``_sync`` package."""

from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Iterable, Iterator, List, Optional, TypeVar

T = TypeVar("T")


def maybe_await(value: Any) -> Any:
    return value


def sleep(seconds: float) -> None:
    time.sleep(seconds)


def gather_limited(funcs: Iterable[Callable[[], T]], limit: int) -> List[T]:
    """Run zero-argument functions on up to ``limit`` threads; results in order."""
    funcs = list(funcs)
    if limit <= 1 or len(funcs) <= 1:
        return [f() for f in funcs]
    with ThreadPoolExecutor(max_workers=min(limit, len(funcs))) as ex:
        return list(ex.map(lambda f: f(), funcs))


def iterate(source: Any) -> Iterator[Any]:
    yield from source


def read_chunk(fileobj: Any, size: int) -> bytes:
    return fileobj.read(size)


def run_in_thread(func: Callable[..., T], *args: Any) -> T:
    return func(*args)


class Background:
    """A daemon thread running ``fn``; ``stop()`` asks it to finish (the caller closes its stream)."""

    def __init__(self, fn: Callable[[], Any]) -> None:
        import threading

        self._thread = threading.Thread(target=self._run, args=(fn,), daemon=True)
        self._thread.start()

    @staticmethod
    def _run(fn: Callable[[], Any]) -> None:
        try:
            fn()
        except Exception:
            pass

    def stop(self) -> None:
        self._thread.join(timeout=5)

    def join(self, timeout: Optional[float] = None) -> None:
        self._thread.join(timeout)

    @property
    def running(self) -> bool:
        return self._thread.is_alive()


def new_lock() -> threading.Lock:
    return threading.Lock()


def ws_recv(ws: Any, timeout: Optional[float]) -> Any:
    """Receive one WebSocket message; raises the built-in ``TimeoutError`` after ``timeout`` seconds."""
    return ws.recv(timeout=timeout)
