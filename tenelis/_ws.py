"""One WebSocket interface over curl_cffi and ``websockets`` (sync and async).

Every connection the transports return has ``send(str | bytes)``, ``recv(timeout=None)`` (text frames
come back as ``str``, binary as ``bytes``) and ``close()``. A closed connection raises
`WebSocketClosed` (with the close ``code`` and ``reason``); a ``recv`` timeout raises the built-in
``TimeoutError``.
"""

from __future__ import annotations

import asyncio
import contextlib
import struct
from typing import Any, Optional, Tuple, Union

Message = Union[str, bytes]


class WebSocketClosed(Exception):
    """The WebSocket is closed; ``code`` and ``reason`` come from the close frame when there was one."""

    def __init__(self, code: Optional[int] = None, reason: str = "") -> None:
        super().__init__(f"WebSocket closed ({code}): {reason}" if reason else f"WebSocket closed ({code})")
        self.code = code
        self.reason = reason


def _close_payload(payload: bytes) -> Tuple[Optional[int], str]:
    if len(payload) >= 2:
        return struct.unpack("!H", payload[:2])[0], payload[2:].decode("utf-8", errors="replace")
    return None, ""


# ---- curl_cffi ---------------------------------------------------------------------------------

_TEXT, _BINARY, _CLOSE = 0x01, 0x02, 0x08


def _curl_frame(ws: Any, data: bytes, flags: int) -> Message:
    if flags & _CLOSE:
        code, reason = _close_payload(data)
        raise WebSocketClosed(code if code is not None else ws.close_code, reason or (ws.close_reason or ""))
    return data.decode("utf-8", errors="replace") if flags & _TEXT else data


class CurlSyncWS:
    def __init__(self, ws: Any) -> None:
        self._ws = ws

    def send(self, data: Message) -> None:
        from curl_cffi.requests import CurlWsFlag

        if isinstance(data, str):
            self._ws.send(data.encode("utf-8"), CurlWsFlag.TEXT)
        else:
            self._ws.send(bytes(data), CurlWsFlag.BINARY)

    def recv(self, timeout: Optional[float] = None) -> Message:
        from curl_cffi.requests.websockets import WebSocketClosed as _Closed
        from curl_cffi.requests.websockets import WebSocketTimeout

        try:
            data, flags = self._ws.recv(timeout=timeout)
        except WebSocketTimeout:
            raise TimeoutError(f"no message within {timeout}s") from None
        except _Closed:
            raise WebSocketClosed(self._ws.close_code, self._ws.close_reason or "") from None
        return _curl_frame(self._ws, data, flags)

    def close(self) -> None:
        with contextlib.suppress(Exception):
            self._ws.close()


class CurlAsyncWS:
    def __init__(self, ws: Any) -> None:
        self._ws = ws

    async def send(self, data: Message) -> None:
        from curl_cffi.requests import CurlWsFlag

        if isinstance(data, str):
            await self._ws.send(data.encode("utf-8"), CurlWsFlag.TEXT)
        else:
            await self._ws.send(bytes(data), CurlWsFlag.BINARY)

    async def recv(self, timeout: Optional[float] = None) -> Message:
        from curl_cffi.requests.websockets import WebSocketClosed as _Closed
        from curl_cffi.requests.websockets import WebSocketTimeout

        try:
            data, flags = await self._ws.recv(timeout=timeout)
        except WebSocketTimeout:
            raise TimeoutError(f"no message within {timeout}s") from None
        except _Closed:
            raise WebSocketClosed(self._ws.close_code, self._ws.close_reason or "") from None
        return _curl_frame(self._ws, data, flags)

    async def close(self) -> None:
        with contextlib.suppress(Exception):
            await self._ws.close()


# ---- websockets (standard backend) -------------------------------------------------------------


def _closed_from(e: Any) -> WebSocketClosed:
    rcvd = getattr(e, "rcvd", None)
    return WebSocketClosed(getattr(rcvd, "code", None), getattr(rcvd, "reason", "") or "")


class WebsocketsSyncWS:
    def __init__(self, conn: Any) -> None:
        self._c = conn

    def send(self, data: Message) -> None:
        from websockets.exceptions import ConnectionClosed

        try:
            self._c.send(data)
        except ConnectionClosed as e:
            raise _closed_from(e) from None

    def recv(self, timeout: Optional[float] = None) -> Message:
        from websockets.exceptions import ConnectionClosed

        try:
            msg: Message = self._c.recv(timeout=timeout)
        except ConnectionClosed as e:
            raise _closed_from(e) from None
        return msg

    def close(self) -> None:
        with contextlib.suppress(Exception):
            self._c.close()


class WebsocketsAsyncWS:
    def __init__(self, conn: Any) -> None:
        self._c = conn

    async def send(self, data: Message) -> None:
        from websockets.exceptions import ConnectionClosed

        try:
            await self._c.send(data)
        except ConnectionClosed as e:
            raise _closed_from(e) from None

    async def recv(self, timeout: Optional[float] = None) -> Message:
        from websockets.exceptions import ConnectionClosed

        try:
            msg: Message = await asyncio.wait_for(self._c.recv(), timeout)
        except asyncio.TimeoutError:
            raise TimeoutError(f"no message within {timeout}s") from None
        except ConnectionClosed as e:
            raise _closed_from(e) from None
        return msg

    async def close(self) -> None:
        with contextlib.suppress(Exception):
            await self._c.close()
