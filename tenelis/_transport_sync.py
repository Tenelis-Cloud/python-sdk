"""Synchronous transport (thread-safe, shared per configuration).

`SyncTransport` holds the logic (retries, timeouts, typed errors, SSE) and sends with urllib3 (the
``standard`` backend); `tenelis._transport_curl.CurlSyncTransport` overrides `_open` and `websocket`
to send through curl_cffi (the default backend).
"""

from __future__ import annotations

import contextlib
import ssl
import threading
import time
import urllib.parse
import urllib.request
from typing import Any, Dict, Iterator, Mapping, Optional, Sequence

import urllib3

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
from ._ws import WebsocketsSyncWS


def _proxy_for(cfg: ClientConfig) -> Optional[str]:
    if cfg.proxy:
        return cfg.proxy
    host = urllib.parse.urlparse(cfg.base_url).hostname or ""
    if urllib.request.proxy_bypass(host):
        return None
    proxies = urllib.request.getproxies()
    return proxies.get("https") if cfg.base_url.startswith("https") else proxies.get("http")


def _ssl_kwargs(cfg: ClientConfig) -> dict:
    if cfg.verify_ssl is False:
        return {"cert_reqs": "CERT_NONE"}
    if isinstance(cfg.verify_ssl, str):
        return {"cert_reqs": "CERT_REQUIRED", "ca_certs": cfg.verify_ssl}
    return {"cert_reqs": "CERT_REQUIRED"}


class StreamResponse:
    """A streaming HTTP response: iterate bytes or lines; always closed by the context manager."""

    def __init__(self, resp: Any, method: str, path: str) -> None:
        self._resp = resp
        self.status: int = resp.status
        self.headers = CaseInsensitiveDict(resp.headers.items())
        self.method = method
        self.path = path

    def iter_bytes(self, chunk_size: int = 1 << 20) -> Iterator[bytes]:
        for chunk in self._resp.stream(chunk_size, decode_content=True):
            if chunk:
                yield chunk

    def iter_lines(self) -> Iterator[str]:
        buf = b""
        for chunk in self._resp.stream(64 * 1024, decode_content=True):
            buf += chunk
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                yield line.decode("utf-8", errors="replace")
        if buf:
            yield buf.decode("utf-8", errors="replace")

    def read(self) -> bytes:
        return self._resp.read(decode_content=True)

    def close(self) -> None:
        with contextlib.suppress(Exception):
            self._resp.release_conn()
        with contextlib.suppress(Exception):
            self._resp.close()


class SyncTransport:
    """HTTP client used by `Sandbox` and `Tenelis`. One instance is shared per `ClientConfig`."""

    _timeout_errors: tuple = (urllib3.exceptions.TimeoutError, TimeoutError)
    _connection_errors: tuple = (urllib3.exceptions.HTTPError, OSError, ssl.SSLError)

    def __init__(self, cfg: ClientConfig) -> None:
        self.cfg = cfg
        if cfg.debug:
            tel.enable_debug_logging()
        proxy = _proxy_for(cfg)
        common = dict(num_pools=8, maxsize=max(1, cfg.max_connections), block=False, retries=False, **_ssl_kwargs(cfg))
        self._pool: urllib3.PoolManager = urllib3.ProxyManager(proxy, **common) if proxy else urllib3.PoolManager(**common)

    # -- core -------------------------------------------------------------------------------
    def _open(
        self, method: str, url: str, body: Any, hdrs: Dict[str, str], chunked: bool, read: Optional[float], stream: bool, uploading: bool
    ) -> Any:
        """Send one request; returns a urllib3-style response (``status``, ``headers``, ``read``, ``stream``, ``release_conn``)."""
        connect = self.cfg.connect_timeout
        if uploading:  # urllib3 applies the connect timeout to writing the body as well
            connect = max(connect, read or 300.0)
        return self._pool.urlopen(
            method,
            url,
            body=body,
            headers=hdrs,
            chunked=chunked,
            preload_content=False,
            redirect=False,
            timeout=urllib3.Timeout(connect=connect, read=read),
        )

    def _send(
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
        body: Any = None
        chunked = False
        if json is not None:
            body = encode_json(json)
            hdrs.setdefault("Content-Type", "application/json")
        elif data is not None:
            if isinstance(data, (bytes, bytearray, memoryview)):
                body = bytes(data)
            elif isinstance(data, str):
                body = data.encode("utf-8")
            elif hasattr(data, "read"):
                body = data
            else:  # iterator of bytes
                body = data
                chunked = True
        replayable = body is None or isinstance(body, bytes)
        uploading = chunked or (body is not None and not isinstance(body, bytes)) or (isinstance(body, bytes) and len(body) > 256 * 1024)
        read = timeout if timeout is not None else (None if stream else self.cfg.request_timeout)
        attempts = 1 + (self.cfg.max_retries if can_retry(method, idempotent, replayable) else 0)
        last: Optional[BaseException] = None
        for attempt in range(attempts):
            t0 = time.perf_counter()
            with tel.span(method, path, self.cfg.base_url, self.cfg.telemetry) as sp:
                try:
                    resp = self._open(method, url, body, hdrs, chunked, read, stream, uploading)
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
                    content = resp.read(decode_content=True)
                    resp.release_conn()
                    err = to_error(method, path, resp.status, content, resp.headers)
                    if err.retryable and attempt + 1 < attempts:
                        time.sleep(backoff_delay(self.cfg, attempt, err))
                        continue
                    raise err
            if attempt + 1 < attempts:
                tel.logger.debug("%s %s retry %d after %s", method, path, attempt + 1, last)
                time.sleep(backoff_delay(self.cfg, attempt))
                continue
        assert last is not None
        if isinstance(last, TenelisError):
            raise last
        raise APIConnectionError(f"{method} {path}: {last}", reason="connection_error") from last

    def request(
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
        resp = self._send(
            method, path, params=params, json=json, data=data, headers=headers, timeout=timeout, idempotent=idempotent, stream=False
        )
        try:
            content = resp.read(decode_content=True)
        finally:
            resp.release_conn()
        return Response(resp.status, CaseInsensitiveDict(resp.headers.items()), content, method, path)

    def call(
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
        resp = self.request(method, path, params=params, json=json, data=data, headers=headers, timeout=timeout, idempotent=idempotent)
        return type_response(method, path_only(path, self.cfg), resp.json())

    @contextlib.contextmanager
    def stream(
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
    ) -> Iterator[StreamResponse]:
        resp = self._send(
            method, path, params=params, json=json, data=data, headers=headers, timeout=timeout, idempotent=idempotent, stream=True
        )
        sr = StreamResponse(resp, method, path)
        try:
            yield sr
        finally:
            sr.close()

    def sse(
        self,
        method: str,
        path: str,
        *,
        params: Params = None,
        json: Any = None,
        timeout: Optional[float] = None,
    ) -> Iterator[SSEEvent]:
        """Yield server-sent events until the server closes the stream."""
        parser = SSEParser()
        with self.stream(method, path, params=params, json=json, headers={"Accept": "text/event-stream"}, timeout=timeout) as resp:
            for line in resp.iter_lines():
                ev = parser.feed_line(line)
                if ev is not None:
                    yield ev
            tail = parser.flush()
            if tail is not None:
                yield tail

    def websocket(self, path: str, *, params: Params = None, subprotocols: Sequence[str] = (), open_timeout: Optional[float] = None) -> Any:
        """Open a WebSocket to the API (``websockets`` sync client), as a `tenelis._ws` connection."""
        from websockets.sync.client import connect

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
            return WebsocketsSyncWS(connect(url, **kwargs))
        except InvalidStatus as e:  # the API refused the upgrade: raise the same typed error as HTTP calls
            resp = e.response
            raise to_error("GET", path, resp.status_code, bytes(resp.body or b""), resp.headers) from None

    def close(self) -> None:
        self._pool.clear()


_LOCK = threading.Lock()
_SHARED: dict = {}


def shared_sync_transport(cfg: ClientConfig) -> SyncTransport:
    """The process-wide pooled transport for this configuration."""
    key = cfg.cache_key()
    with _LOCK:
        t = _SHARED.get(key)
        if t is None:
            t = make_sync_transport(cfg)
            _SHARED[key] = t
        return t


def make_sync_transport(cfg: ClientConfig) -> SyncTransport:
    """A transport for ``cfg.http_backend``: ``curl_cffi`` (default) or ``standard`` (urllib3)."""
    backend = (cfg.http_backend or "curl_cffi").lower()
    if backend in ("curl_cffi", "curl"):
        from ._transport_curl import CurlSyncTransport

        return CurlSyncTransport(cfg)
    if backend in ("standard", "urllib3"):
        return SyncTransport(cfg)
    raise ValueError(f"unknown http_backend {cfg.http_backend!r}: use 'curl_cffi' or 'standard'")
