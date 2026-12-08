# This file is generated from tenelis/_async by scripts/unasync.py. Do not edit.
"""Interactive terminals (PTY) inside a sandbox over a WebSocket."""

from __future__ import annotations

import json
from typing import (
    TYPE_CHECKING,
    Any,
    Iterator,
    Callable,
    Dict,
    List,
    Optional,
    Union,
)

from .._sync_helpers import Background, maybe_await

if TYPE_CHECKING:
    from .sandbox import Sandbox


class Pty:
    """Start interactive terminal sessions (``sandbox.pty``).

    Example:
        term = sandbox.pty.create(cols=120, rows=40)
        term.send("ls -la\\n")
        for chunk in term:
            print(chunk.decode(errors="replace"), end="")
    """

    def __init__(self, sandbox: "Sandbox") -> None:
        self._sbx = sandbox

    def create(
        self,
        *,
        cols: int = 120,
        rows: int = 36,
        cwd: Optional[str] = None,
        command: Optional[str] = None,
        env: Optional[Dict[str, str]] = None,
        on_data: Optional[Callable[[bytes], Any]] = None,
    ) -> "PtySession":
        """Open a terminal running a login shell (or ``command``) and return the session.

        ``on_data(bytes)`` receives output in the background; without it, iterate the session.
        """
        params: Dict[str, Any] = {"cols": cols, "rows": rows}
        if cwd:
            params["cwd"] = cwd
        if command:
            params["cmd"] = command
        if env:
            params["env"] = [f"{k}={v}" for k, v in env.items()]
        ws = self._sbx._t.websocket(f"/v1/sandboxes/{self._sbx.sandbox_id}/terminal", params=params)
        session = PtySession(ws, cols=cols, rows=rows)
        if on_data is not None:
            session._start_reader(on_data)
        return session


class PtySession:
    """A live terminal. Send keystrokes with `send()`, read output by iterating, resize, `wait()`."""

    def __init__(self, ws: Any, *, cols: int, rows: int) -> None:
        self._ws = ws
        self.cols = cols
        self.rows = rows
        self.exit_code: Optional[int] = None
        self._closed = False
        self._reader: Optional[Background] = None
        self._buffer: List[bytes] = []

    def send(self, data: Union[str, bytes]) -> None:
        """Type into the terminal (``"\\n"`` presses Enter, ``"\\x03"`` is Ctrl+C)."""
        self._ws.send(data.encode("utf-8") if isinstance(data, str) else bytes(data))

    def resize(self, cols: int, rows: int) -> None:
        self.cols, self.rows = cols, rows
        self._ws.send(json.dumps({"type": "resize", "cols": cols, "rows": rows}))

    def recv(self) -> Optional[bytes]:
        """The next chunk of output, or ``None`` once the terminal has exited."""
        while not self._closed:
            try:
                msg = self._ws.recv()
            except Exception:
                self._closed = True
                return None
            if isinstance(msg, (bytes, bytearray)):
                return bytes(msg)
            try:
                ctrl = json.loads(msg)
            except ValueError:
                return msg.encode("utf-8")
            if isinstance(ctrl, dict) and ctrl.get("type") == "exit":
                self.exit_code = int(ctrl.get("exit_code") or 0)
                self._closed = True
                return None
            return msg.encode("utf-8")
        return None

    def __iter__(self) -> Iterator[bytes]:
        while True:
            chunk = self.recv()
            if chunk is None:
                return
            yield chunk

    def read_until(self, marker: Union[str, bytes], *, max_bytes: int = 16 * 1024 * 1024) -> bytes:
        """Collect output until ``marker`` appears (handy for scripted interactions)."""
        want = marker.encode("utf-8") if isinstance(marker, str) else marker
        buf = bytearray()
        while want not in buf and len(buf) < max_bytes:
            chunk = self.recv()
            if chunk is None:
                break
            buf += chunk
        return bytes(buf)

    def wait(self) -> int:
        """Read until the terminal exits; returns the exit code (-1 if unknown)."""
        for _ in self:
            pass
        return -1 if self.exit_code is None else self.exit_code

    def _start_reader(self, on_data: Callable[[bytes], Any]) -> None:
        def pump() -> None:
            for chunk in self:
                maybe_await(on_data(chunk))

        self._reader = Background(pump)

    def kill(self) -> None:
        """Send Ctrl+C then close the terminal."""
        try:
            self.send("\x03")
        except Exception:
            pass
        self.close()

    def close(self) -> None:
        self._closed = True
        try:
            self._ws.close()
        except Exception:
            pass
        if self._reader is not None:
            self._reader.stop()

    def __enter__(self) -> "PtySession":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()
