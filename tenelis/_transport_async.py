"""Asynchronous transport (safe to share across tasks; one connection pool per event loop).

`AsyncTransport` holds the logic (retries, timeouts, typed errors, SSE) and sends with aiohttp (the
``standard`` backend); `tenelis._transport_curl.CurlAsyncTransport` overrides `_open` and `websocket`
to send through curl_cffi (the default backend).
"""

from __future__ import annotations

import asyncio
import atexit
import contextlib
import ssl
import threading
import time
import weakref
from typing import Any, AsyncIterator, Dict, Mapping, Optional, Sequence, Tuple

import aiohttp

from . import _telemetry as tel
from ._config import ClientConfig
from ._errors import APIConnectionError, APITimeoutError, TenelisError
from ._model import type_response
from ._transport_base import (
    CaseInsensitiveDict,
    Params,
    Response,
    SSEEvent,
    SSEParser,
    backoff_delay,
    base_headers,
    build_url,
    can_retry,
    encode_json,
    path_only,
    to_error,
)
from ._ws import WebsocketsAsyncWS


def _ssl_arg(cfg: ClientConfig) -> Any:
    if cfg.verify_ssl is False:
        return False
    if isinstance(cfg.verify_ssl, str):
        return ssl.create_default_context(cafile=cfg.verify_ssl)
    return True


class AsyncStreamResponse:
    """A streaming HTTP response for the async client."""

    def __init__(self, resp: Any, method: str, path: str) -> None:
        self._resp = resp
        self.status: int = resp.status
        self.headers = CaseInsensitiveDict(resp.headers.items())
        self.method = method
        self.path = path

    async def iter_bytes(self, chunk_size: int = 1 << 20) -> AsyncIterator[bytes]:
        async for chunk in self._resp.content.iter_chunked(chunk_size):
            if chunk:
                yield chunk

    async def iter_lines(self) -> AsyncIterator[str]:
        buf = b""
        async for chunk in self._resp.content.iter_any():
            buf += chunk
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                yield line.decode("utf-8", errors="replace")
        if buf:
            yield buf.decode("utf-8", errors="replace")

    async def read(self) -> bytes:
        return await self._resp.read()

    async def close(self) -> None:
        await _release(self._resp)


async def _release(resp: Any) -> None:
    """Return a response's connection to the pool (aiohttp's release() is sync, curl_cffi's is async)."""
    r = resp.release()
    if r is not None and hasattr(r, "__await__"):
        await r


# Sessions are kept alive for the life of their event loop and closed quietly afterwards, so code
# that never calls ``await client.close()`` does not trigger aiohttp's "Unclosed client session".
_SESSIONS: Dict[Tuple[int, tuple], Tuple["weakref.ref[asyncio.AbstractEventLoop]", aiohttp.ClientSession]] = {}
_SESSIONS_LOCK = threading.Lock()


def _quiet_close(session: aiohttp.ClientSession) -> None:
    conn = session.connector
    if conn is not None and not conn.closed:
        with contextlib.suppress(Exception):
            conn._close()  # sync close of pooled sockets; marks the session closed


def _reap_dead_loops() -> None:
    for key, (loop_ref, sess) in list(_SESSIONS.items()):
        loop = loop_ref()
        if loop is None or loop.is_closed():
            _quiet_close(sess)
            _SESSIONS.pop(key, None)


@atexit.register
def _close_all() -> None:
    for _, sess in list(_SESSIONS.values()):
        _quiet_close(sess)
    _SESSIONS.clear()


class AsyncTransport:
    """HTTP client used by `AsyncSandbox` and `AsyncTenelis`. Safe to share across tasks."""

    _timeout_errors: tuple = (asyncio.TimeoutError,)
    _connection_errors: tuple = (aiohttp.ClientError, OSError)

    def __init__(self, cfg: ClientConfig) -> None:
        self.cfg = cfg
        if cfg.debug:
            tel.enable_debug_logging()

    def _session(self) -> aiohttp.ClientSession:
        loop = asyncio.get_running_loop()
        key = (id(loop), self.cfg.cache_key())
        with _SESSIONS_LOCK:
            entry = _SESSIONS.get(key)
            if entry is not None and entry[0]() is loop and not entry[1].closed:
                return entry[1]
            _reap_dead_loops()
            connector = aiohttp.TCPConnector(limit=max(1, self.cfg.max_connections), ssl=_ssl_arg(self.cfg))
            sess = aiohttp.ClientSession(connector=connector, trust_env=self.cfg.proxy is None, auto_decompress=True)
            _SESSIONS[key] = (weakref.ref(loop), sess)
            return sess

    async def _open(self, method: str, url: str, body: Any, hdrs: Dict[str, str], read: Optional[float], stream: bool) -> Any:
        """Send one request; returns an aiohttp-style response (``status``, ``headers``, ``read``, ``content``, ``release``)."""
        timeout = aiohttp.ClientTimeout(total=None, connect=self.cfg.connect_timeout, sock_connect=self.cfg.connect_timeout, sock_read=read)
        return await self._session().request(
            method, url, data=body, headers=hdrs, timeout=timeout, allow_redirects=False, proxy=self.cfg.proxy
        )

    async def _send(
        self,
        method: str,
        path: str,
        *,
        params: Params,
        json: Any,
        data: Any,
        headers: Optional[Mapping[str, str]],
        timeout: Optional[float],
        idempotent: bool,
        stream: bool,
    ) -> Any:
        url = build_url(self.cfg, path, params)
        hdrs = base_headers(self.cfg, headers)
        hdrs.pop("Accept-Encoding", None)  # aiohttp negotiates and decodes gzip itself
        body: Any = None
        if json is not None:
            body = encode_json(json)
            hdrs.setdefault("Content-Type", "application/json")
        elif data is not None:
            body = data.encode("utf-8") if isinstance(data, str) else data
        replayable = body is None or isinstance(body, (bytes, bytearray))
        read = timeout if timeout is not None else (None if stream else self.cfg.request_timeout)
        attempts = 1 + (self.cfg.max_retries if can_retry(method, idempotent, replayable) else 0)
        last: Optional[BaseException] = None
        for attempt in range(attempts):
            t0 = time.perf_counter()
            with tel.span(method, path, self.cfg.base_url, self.cfg.telemetry) as sp:
                try:
                    resp = await self._open(method, url, body, hdrs, read, stream)
                except self._timeout_errors as e:
                    last = APITimeoutError(f"{method} {path}: no response within the timeout", reason="timeout")
                    last.__cause__ = e
                    tel.record_error(sp, last)
                except self._connection_errors as e:
                    last = APIConnectionError(f"{method} {path}: could not reach the Tenelis API ({e})", reason="connection_error")
                    last.__cause__ = e
                    tel.record_error(sp, last)
                else:
                    tel.record_status(sp, resp.status)
                    tel.logger.debug("%s %s -> %s (%.0f ms)", method, path, resp.status, (time.perf_counter() - t0) * 1000)
                    if resp.status < 400:
                        return resp
                    content = await resp.read()
                    await _release(resp)
                    err = to_error(method, path, resp.status, content, resp.headers)
                    if err.retryable and attempt + 1 < attempts:
                        await asyncio.sleep(backoff_delay(self.cfg, attempt, err))
                        continue
                    raise err
            if attempt + 1 < attempts:
                tel.logger.debug("%s %s retry %d after %s", method, path, attempt + 1, last)
                await asyncio.sleep(backoff_delay(self.cfg, attempt))
                continue
        assert last is not None
        if isinstance(last, TenelisError):
            raise last
        raise APIConnectionError(f"{method} {path}: {last}", reason="connection_error") from last

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: Params = None,
        json: Any = None,
        data: Any = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Optional[float] = None,
        idempotent: bool = False,
    ) -> Response:
        resp = await self._send(
            method, path, params=params, json=json, data=data, headers=headers, timeout=timeout, idempotent=idempotent, stream=False
        )
        try:
            content = await resp.read()
        finally:
            await _release(resp)
        return Response(resp.status, CaseInsensitiveDict(resp.headers.items()), content, method, path)

    async def call(
        self,
        method: str,
        path: str,
        *,
        params: Params = None,
        json: Any = None,
        data: Any = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Optional[float] = None,
        idempotent: bool = False,
    ) -> Any:
        """Send a request and return the decoded JSON body, typed by route (``{}`` for empty bodies)."""
        resp = await self.request(
            method, path, params=params, json=json, data=data, headers=headers, timeout=timeout, idempotent=idempotent
        )
        return type_response(method, path_only(path, self.cfg), resp.json())

    @contextlib.asynccontextmanager
    async def stream(
        self,
        method: str,
        path: str,
        *,
        params: Params = None,
        json: Any = None,
        data: Any = None,
        headers: Optional[Mapping[str, str]] = None,
        timeout: Optional[float] = None,
        idempotent: bool = False,
    ) -> AsyncIterator[AsyncStreamResponse]:
        resp = await self._send(
            method, path, params=params, json=json, data=data, headers=headers, timeout=timeout, idempotent=idempotent, stream=True
        )
        sr = AsyncStreamResponse(resp, method, path)
        try:
            yield sr
        finally:
            await sr.close()

    async def sse(
        self,
        method: str,
        path: str,
        *,
        params: Params = None,
        json: Any = None,
        timeout: Optional[float] = None,
    ) -> AsyncIterator[SSEEvent]:
        """Yield server-sent events until the server closes the stream."""
        parser = SSEParser()
        async with self.stream(method, path, params=params, json=json, headers={"Accept": "text/event-stream"}, timeout=timeout) as resp:
            async for line in resp.iter_lines():
                ev = parser.feed_line(line)
                if ev is not None:
                    yield ev
            tail = parser.flush()
            if tail is not None:
                yield tail

    async def websocket(
        self, path: str, *, params: Params = None, subprotocols: Sequence[str] = (), open_timeout: Optional[float] = None
    ) -> Any:
        """Open a WebSocket to the API (``websockets`` asyncio client)."""
        from websockets.asyncio.client import connect

        url = build_url(self.cfg, path, params).replace("https://", "wss://", 1).replace("http://", "ws://", 1)
        headers = base_headers(self.cfg)
        headers.pop("Accept-Encoding", None)
        # close_timeout: a refused upgrade otherwise waits 10 s for the server to drop the connection
        kwargs: dict = {"additional_headers": headers, "open_timeout": open_timeout or self.cfg.connect_timeout + 20, "max_size": None, "close_timeout": 1}
        if url.startswith("wss://"):
            ctx = ssl.create_default_context(cafile=self.cfg.verify_ssl if isinstance(self.cfg.verify_ssl, str) else None)
            if self.cfg.verify_ssl is False:
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
            kwargs["ssl"] = ctx
        if subprotocols:
            kwargs["subprotocols"] = list(subprotocols)
        from websockets.exceptions import InvalidStatus

        try:
            return WebsocketsAsyncWS(await connect(url, **kwargs))
        except InvalidStatus as e:  # the API refused the upgrade: raise the same typed error as HTTP calls
            resp = e.response
            raise to_error("GET", path, resp.status_code, bytes(resp.body or b""), resp.headers) from None

    async def close(self) -> None:
        """Close this configuration's connection pool for the current event loop."""
        loop = asyncio.get_running_loop()
        key = (id(loop), self.cfg.cache_key())
        with _SESSIONS_LOCK:
            entry = _SESSIONS.pop(key, None)
        if entry is not None:
            await entry[1].close()


_ATRANSPORTS: Dict[tuple, AsyncTransport] = {}


def shared_async_transport(cfg: ClientConfig) -> AsyncTransport:
    key = cfg.cache_key()
    t = _ATRANSPORTS.get(key)
    if t is None:
        t = make_async_transport(cfg)
        _ATRANSPORTS[key] = t
    return t


def make_async_transport(cfg: ClientConfig) -> AsyncTransport:
    """A transport for ``cfg.http_backend``: ``curl_cffi`` (default) or ``standard`` (aiohttp)."""
    backend = (cfg.http_backend or "curl_cffi").lower()
    if backend in ("curl_cffi", "curl"):
        from ._transport_curl import CurlAsyncTransport

        return CurlAsyncTransport(cfg)
    if backend in ("standard", "aiohttp"):
        return AsyncTransport(cfg)
    raise ValueError(f"unknown http_backend {cfg.http_backend!r}: use 'curl_cffi' or 'standard'")
