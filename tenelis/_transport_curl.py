"""The default HTTP backend: curl_cffi, impersonating a browser's TLS and HTTP/2 fingerprint.

`CurlSyncTransport` and `CurlAsyncTransport` reuse all the logic of `SyncTransport` and
`AsyncTransport` (retries, timeouts, typed errors, SSE, telemetry) and only replace how one request
is sent (`_open`) and how a WebSocket is opened.

curl applies a total timeout to buffered requests but an idle timeout (no bytes for N seconds) to
streamed ones. Uploads and streaming downloads therefore use streamed mode, so a large transfer on a
slow link is not cut off while it is making progress.
"""

from __future__ import annotations

import asyncio
import re
import threading
import weakref
from typing import Any, AsyncIterator, Dict, Iterator, NoReturn, Optional, Sequence, Tuple

from curl_cffi.curl import CurlError, CurlOpt
from curl_cffi.requests import AsyncSession, Session
from curl_cffi.requests.exceptions import Timeout as CurlTimeout

from ._config import ClientConfig
from ._errors import APIConnectionError
from ._transport_async import AsyncTransport
from ._transport_base import Params, base_headers, build_url
from ._transport_sync import SyncTransport, _proxy_for
from ._ws import CurlAsyncWS, CurlSyncWS

_NO_IDLE_LIMIT = 7 * 24 * 3600.0  # "no read timeout" for streams (curl needs a number)
_WS_MAX_MESSAGE = 256 * 1024 * 1024
_REFUSED = re.compile(r"Refused WebSocket upgrade: (\d+)")


def _session_kwargs(cfg: ClientConfig) -> Dict[str, Any]:
    kw: Dict[str, Any] = {"impersonate": cfg.impersonate or "chrome", "allow_redirects": False}
    if cfg.verify_ssl is False:
        kw["verify"] = False
    elif isinstance(cfg.verify_ssl, str):
        kw["curl_options"] = {CurlOpt.CAINFO: cfg.verify_ssl}
    proxy = _proxy_for(cfg)
    if proxy:
        kw["proxy"] = proxy
    return kw


def _headers(cfg: ClientConfig, hdrs: Dict[str, str]) -> Dict[str, str]:
    # curl negotiates (gzip, br, zstd) and decodes compression itself, like the browser it imitates
    return {k: v for k, v in hdrs.items() if k.lower() != "accept-encoding"}


def _timeout(cfg: ClientConfig, read: Optional[float]) -> Tuple[float, float]:
    return (cfg.connect_timeout, read if read is not None else _NO_IDLE_LIMIT)


def _ws_headers(cfg: ClientConfig) -> Dict[str, str]:
    return _headers(cfg, base_headers(cfg))


def _ws_url(cfg: ClientConfig, path: str, params: Params) -> str:
    return build_url(cfg, path, params).replace("https://", "wss://", 1).replace("http://", "ws://", 1)


# ---- sync --------------------------------------------------------------------------------------


class _CurlResponse:
    """A curl_cffi response with the urllib3-style methods `SyncTransport` uses."""

    def __init__(self, resp: Any, streamed: bool) -> None:
        self._r = resp
        self._streamed = streamed
        self.status: int = resp.status_code
        self.headers = resp.headers

    def read(self, decode_content: bool = True) -> bytes:
        if self._streamed:
            return b"".join(c for c in self._r.iter_content() if c)
        return bytes(self._r.content)

    def stream(self, amt: int = 1 << 20, decode_content: bool = True) -> Iterator[bytes]:
        source = self._r.iter_content() if self._streamed else iter([bytes(self._r.content)])
        for chunk in source:  # curl delivers its own chunk sizes: split to at most ``amt``
            for i in range(0, len(chunk), amt):
                yield chunk[i : i + amt]

    def release_conn(self) -> None:
        if not self._streamed:
            return
        r = self._r
        task = getattr(r, "stream_task", None)
        if task is None or task.done():
            r.close()
            return
        # curl only notices the stop flag when more data arrives, so closing an idle stream (an
        # event stream with nothing to say) would block: stop it and finish cleanup in the background.
        if getattr(r, "quit_now", None) is not None:
            r.quit_now.set()
        threading.Thread(target=_close_quietly, args=(r,), name="tenelis-stream-close", daemon=True).start()

    close = release_conn


def _close_quietly(resp: Any) -> None:
    try:
        resp.close()
    except Exception:
        pass


class CurlSyncTransport(SyncTransport):
    """`SyncTransport` sending through curl_cffi (thread-safe: one curl handle per thread)."""

    _timeout_errors: tuple = (CurlTimeout,)
    _connection_errors: tuple = (CurlError, OSError)

    def __init__(self, cfg: ClientConfig) -> None:
        self.cfg = cfg
        if cfg.debug:
            from . import _telemetry as tel

            tel.enable_debug_logging()
        self._session = Session(**_session_kwargs(cfg))

    def _open(
        self, method: str, url: str, body: Any, hdrs: Dict[str, str], chunked: bool, read: Optional[float], stream: bool, uploading: bool
    ) -> Any:
        streamed = stream or uploading
        resp = self._session.request(
            method,  # type: ignore[arg-type]  # any method string; curl_cffi's stubs list a subset
            url,
            content=body,
            headers=_headers(self.cfg, hdrs),
            timeout=_timeout(self.cfg, read),
            stream=streamed,
        )
        return _CurlResponse(resp, streamed)

    def websocket(self, path: str, *, params: Params = None, subprotocols: Sequence[str] = (), open_timeout: Optional[float] = None) -> Any:
        """Open a WebSocket to the API through curl_cffi."""
        hdrs = _ws_headers(self.cfg)
        if subprotocols:
            hdrs["Sec-WebSocket-Protocol"] = ", ".join(subprotocols)
        try:
            ws = self._session.ws_connect(
                _ws_url(self.cfg, path, params),
                headers=hdrs,
                timeout=open_timeout or self.cfg.connect_timeout + 20,
                max_message_size=_WS_MAX_MESSAGE,
            )
        except CurlError as e:
            self._raise_refused(e, path, params)
        return CurlSyncWS(ws)

    def _raise_refused(self, e: CurlError, path: str, params: Params) -> NoReturn:
        m = _REFUSED.search(str(e))
        if m:  # curl drops the refusal's body: repeat as a plain GET to raise the API's typed error
            self.request("GET", path, params=params)
            raise APIConnectionError(
                f"GET {path}: WebSocket upgrade refused ({m.group(1)})", status=int(m.group(1)), reason="websocket_refused"
            )
        raise APIConnectionError(f"GET {path}: could not open a WebSocket ({e})", reason="connection_error") from e

    def close(self) -> None:
        self._session.close()


# ---- async -------------------------------------------------------------------------------------


class _CurlContent:
    def __init__(self, resp: "_CurlAsyncResponse") -> None:
        self._resp = resp

    async def iter_chunked(self, n: int) -> AsyncIterator[bytes]:
        async for chunk in self._resp._chunks(n):
            yield chunk

    async def iter_any(self) -> AsyncIterator[bytes]:
        async for chunk in self._resp._chunks(None):
            yield chunk


class _CurlAsyncResponse:
    """A curl_cffi async response with the aiohttp-style methods `AsyncTransport` uses."""

    def __init__(self, resp: Any, streamed: bool) -> None:
        self._r = resp
        self._streamed = streamed
        self.status: int = resp.status_code
        self.headers = resp.headers
        self.content = _CurlContent(self)

    async def _chunks(self, n: Optional[int]) -> AsyncIterator[bytes]:
        if self._streamed:
            async for chunk in self._r.aiter_content():
                for i in range(0, len(chunk), n or len(chunk) or 1):  # at most ``n`` bytes per chunk
                    yield chunk[i : i + (n or len(chunk))]
            return
        data = bytes(self._r.content)
        step = n or len(data) or 1
        for i in range(0, len(data), step):
            yield data[i : i + step]

    async def read(self) -> bytes:
        if self._streamed:
            return b"".join([c async for c in self._r.aiter_content() if c])
        return bytes(self._r.content)

    async def release(self) -> None:
        if not self._streamed:
            return
        r = self._r
        if getattr(r, "quit_now", None) is not None:
            r.quit_now.set()
        task = getattr(r, "astream_task", None)
        if task is not None and not task.done():
            task.cancel()  # aclose() would wait for the server to end the stream
        if task is not None:
            await asyncio.gather(task, return_exceptions=True)


# One AsyncSession per (event loop, configuration), like the aiohttp sessions.
_ASESSIONS: Dict[Tuple[int, tuple], Tuple["weakref.ref[asyncio.AbstractEventLoop]", AsyncSession]] = {}
_ALOCK = threading.Lock()


class CurlAsyncTransport(AsyncTransport):
    """`AsyncTransport` sending through curl_cffi."""

    _timeout_errors: tuple = (CurlTimeout, asyncio.TimeoutError)
    _connection_errors: tuple = (CurlError, OSError)

    def _curl_session(self) -> AsyncSession:
        loop = asyncio.get_running_loop()
        key = (id(loop), self.cfg.cache_key())
        with _ALOCK:
            entry = _ASESSIONS.get(key)
            if entry is not None and entry[0]() is loop:
                return entry[1]
            for k, (ref, _) in list(_ASESSIONS.items()):
                lp = ref()
                if lp is None or lp.is_closed():
                    _ASESSIONS.pop(k, None)
            sess = AsyncSession(max_clients=max(1, self.cfg.max_connections), **_session_kwargs(self.cfg))
            _ASESSIONS[key] = (weakref.ref(loop), sess)
            return sess

    async def _open(self, method: str, url: str, body: Any, hdrs: Dict[str, str], read: Optional[float], stream: bool) -> Any:
        uploading = body is not None and (not isinstance(body, (bytes, bytearray)) or len(body) > 256 * 1024)
        streamed = stream or uploading
        resp = await self._curl_session().request(
            method,  # type: ignore[arg-type]  # any method string; curl_cffi's stubs list a subset
            url,
            content=body,
            headers=_headers(self.cfg, hdrs),
            timeout=_timeout(self.cfg, read),
            stream=streamed,
        )
        return _CurlAsyncResponse(resp, streamed)

    async def websocket(
        self, path: str, *, params: Params = None, subprotocols: Sequence[str] = (), open_timeout: Optional[float] = None
    ) -> Any:
        """Open a WebSocket to the API through curl_cffi."""
        hdrs = _ws_headers(self.cfg)
        if subprotocols:
            hdrs["Sec-WebSocket-Protocol"] = ", ".join(subprotocols)
        try:
            ws = await self._curl_session().ws_connect(
                _ws_url(self.cfg, path, params),
                headers=hdrs,
                timeout=open_timeout or self.cfg.connect_timeout + 20,
                max_message_size=_WS_MAX_MESSAGE,
            )
        except CurlError as e:
            m = _REFUSED.search(str(e))
            if m:  # curl drops the refusal's body: repeat as a plain GET to raise the API's typed error
                await self.request("GET", path, params=params)
                raise APIConnectionError(
                    f"GET {path}: WebSocket upgrade refused ({m.group(1)})", status=int(m.group(1)), reason="websocket_refused"
                ) from None
            raise APIConnectionError(f"GET {path}: could not open a WebSocket ({e})", reason="connection_error") from e
        return CurlAsyncWS(ws)

    async def close(self) -> None:
        loop = asyncio.get_running_loop()
        with _ALOCK:
            entry = _ASESSIONS.pop((id(loop), self.cfg.cache_key()), None)
        if entry is not None:
            await entry[1].close()
