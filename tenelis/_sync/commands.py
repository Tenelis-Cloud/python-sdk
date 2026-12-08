# This file is generated from tenelis/_async by scripts/unasync.py. Do not edit.
"""Shell commands: run and wait, stream output live, or start in the background and control them."""

from __future__ import annotations

import base64
from typing import (
    TYPE_CHECKING,
    Any,
    Iterator,
    Callable,
    Dict,
    List,
    Literal,
    Optional,
    Union,
    overload,
)

from .._sync_helpers import maybe_await
from .._errors import ConflictError
from .._results import ExecResult, OutputEvent, ProcessInfo

if TYPE_CHECKING:
    from .sandbox import Sandbox

OutputCallback = Callable[[str], Any]


class Commands:
    """Run and manage processes in a sandbox (``sandbox.commands``).

    Example:
        result = sandbox.commands.run("pytest -q", cwd="/workspace/app", timeout=120)
        server = sandbox.commands.run("python3 -m http.server 8000", background=True)
        server.kill()
    """

    def __init__(self, sandbox: "Sandbox") -> None:
        self._sbx = sandbox

    def _p(self, op: str = "") -> str:
        return f"/v1/sandboxes/{self._sbx.sandbox_id}/processes" + (f"/{op}" if op else "")

    @overload
    def run(
        self,
        command: str,
        *,
        cwd: Optional[str] = None,
        env: Optional[Dict[str, str]] = None,
        user: Optional[str] = None,
        timeout: Optional[int] = 60,
        check: bool = False,
        background: Literal[False] = False,
        on_stdout: Optional[OutputCallback] = None,
        on_stderr: Optional[OutputCallback] = None,
        stdin: bool = False,
        tag: Optional[str] = None,
    ) -> ExecResult: ...

    @overload
    def run(
        self,
        command: str,
        *,
        cwd: Optional[str] = None,
        env: Optional[Dict[str, str]] = None,
        user: Optional[str] = None,
        timeout: Optional[int] = 60,
        check: bool = False,
        background: Literal[True],
        on_stdout: Optional[OutputCallback] = None,
        on_stderr: Optional[OutputCallback] = None,
        stdin: bool = False,
        tag: Optional[str] = None,
    ) -> "CommandHandle": ...

    @overload
    def run(
        self,
        command: str,
        *,
        cwd: Optional[str] = None,
        env: Optional[Dict[str, str]] = None,
        user: Optional[str] = None,
        timeout: Optional[int] = 60,
        check: bool = False,
        background: bool,
        on_stdout: Optional[OutputCallback] = None,
        on_stderr: Optional[OutputCallback] = None,
        stdin: bool = False,
        tag: Optional[str] = None,
    ) -> Union[ExecResult, "CommandHandle"]: ...

    def run(
        self,
        command: str,
        *,
        cwd: Optional[str] = None,
        env: Optional[Dict[str, str]] = None,
        user: Optional[str] = None,
        timeout: Optional[int] = 60,
        check: bool = False,
        background: bool = False,
        on_stdout: Optional[OutputCallback] = None,
        on_stderr: Optional[OutputCallback] = None,
        stdin: bool = False,
        tag: Optional[str] = None,
    ) -> Union[ExecResult, "CommandHandle"]:
        """Run a shell command (bash).

        - Default: wait for it and return an `ExecResult` (``stdout``, ``stderr``, ``exit_code``, ``ok``).
        - ``on_stdout`` / ``on_stderr``: called with each chunk of output as it is produced.
        - ``background=True``: return at once with an `CommandHandle` (``wait()``, ``kill()``,
          ``send_stdin()``, iterate its output). Background commands run until they exit or ``timeout``.
        - ``timeout`` (seconds, default 60; ``None`` = no limit) kills the command; the result then
          has ``timed_out=True``. ``check=True`` raises `CommandError` on a non-zero exit.
        - ``stdin=True`` keeps standard input open so you can ``send_stdin()`` to it.
        """
        if not background and on_stdout is None and on_stderr is None and not stdin:
            return self._sbx.run(command, cwd=cwd, env=env, user=user, timeout=timeout, check=check)
        handle = self.start(
            command,
            cwd=cwd,
            env=env,
            user=user,
            timeout=None if background and timeout == 60 else timeout,
            stdin=stdin,
            tag=tag,
        )
        if background:
            return handle
        return handle.wait(on_stdout=on_stdout, on_stderr=on_stderr, check=check)

    def start(
        self,
        command: str,
        *,
        cwd: Optional[str] = None,
        env: Optional[Dict[str, str]] = None,
        user: Optional[str] = None,
        timeout: Optional[int] = None,
        stdin: bool = False,
        tag: Optional[str] = None,
    ) -> "CommandHandle":
        """Start a command in the background and return its handle."""
        body: Dict[str, Any] = {"command": command}
        if cwd:
            body["cwd"] = cwd
        if env:
            body["env"] = env
        if user:
            body["user"] = user
        if timeout:
            body["timeout_seconds"] = int(timeout)
        if stdin:
            body["stdin"] = True
        if tag:
            body["tag"] = tag
        res = self._sbx._t.call("POST", self._p(), json=body)
        return CommandHandle(self, int(res["pid"]), command=command, tag=str(res.get("tag") or tag or ""))

    def list(self) -> List[ProcessInfo]:
        """Background processes started through the API (running, and finished within the last hour)."""
        res = self._sbx._t.call("GET", self._p(), idempotent=True)
        return [ProcessInfo.from_dict(p) for p in res.get("processes", []) or []]

    def get(self, pid: int) -> ProcessInfo:
        return ProcessInfo.from_dict(self._sbx._t.call("GET", self._p(str(pid)), idempotent=True))

    def connect(self, pid: int) -> "CommandHandle":
        """A handle for a background process started earlier (e.g. from another program)."""
        info = self.get(pid)
        return CommandHandle(self, pid, command=info.command, tag=info.tag)

    def kill(self, pid: int, *, signal: str = "SIGKILL") -> bool:
        """Signal a process. Returns False if it had already exited (not an error)."""
        try:
            self._sbx._t.call("POST", self._p(f"{pid}/signal"), json={"signal": signal})
            return True
        except ConflictError as e:
            if e.reason == "process_exited":
                return False
            raise

    def send_stdin(self, pid: int, data: Union[str, bytes]) -> None:
        if isinstance(data, bytes):
            body: Dict[str, Any] = {"data_base64": base64.b64encode(data).decode()}
        else:
            body = {"data": data}
        self._sbx._t.call("POST", self._p(f"{pid}/stdin"), json=body)

    def close_stdin(self, pid: int) -> None:
        self._sbx._t.call("POST", self._p(f"{pid}/stdin/close"), json={})


class CommandHandle:
    """A command running in the background.

    Example:
        handle = sandbox.run("npm run dev", background=True)
        for event in handle:          # live output until the process exits
            print(event.type, event.data, end="")
        result = handle.wait()        # ExecResult
    """

    def __init__(self, commands: Commands, pid: int, *, command: str = "", tag: str = "") -> None:
        self._cmds = commands
        self.pid = pid
        self.command = command
        self.tag = tag
        self.stdout = ""
        self.stderr = ""
        self.exit_code: Optional[int] = None
        self.timed_out = False
        self.error: Optional[str] = None
        self._next_seq = 0

    def __repr__(self) -> str:
        state = "running" if self.exit_code is None else f"exit_code={self.exit_code}"
        return f"CommandHandle(pid={self.pid}, {state}, command={self.command[:40]!r})"

    def events(self, *, from_start: bool = False) -> Iterator[OutputEvent]:
        """Yield output as it arrives (``OutputEvent(type, data)``) until the process exits.

        Output already seen through this handle is skipped unless ``from_start=True``.
        """
        offset = 0 if from_start else self._next_seq
        for ev in self._cmds._sbx._t.sse("GET", self._cmds._p(f"{self.pid}/events"), params={"offset": offset}):
            data = ev.data if isinstance(ev.data, dict) else {}
            seq = int(data.get("seq", 0) or 0)
            kind = data.get("type")
            self._next_seq = max(self._next_seq, seq + 1)
            if kind == "stdout":
                text = str(data.get("data") or "")
                self.stdout += text
                yield OutputEvent("stdout", text, seq)
            elif kind == "stderr":
                text = str(data.get("data") or "")
                self.stderr += text
                yield OutputEvent("stderr", text, seq)
            elif kind == "exit":
                code = data.get("exit_code")
                self.exit_code = int(code) if code is not None else -1
                self.timed_out = bool(data.get("timed_out", False))
                self.error = data.get("error") or None
                return

    def __iter__(self) -> Iterator[OutputEvent]:
        return self.events()

    def wait(
        self,
        *,
        on_stdout: Optional[OutputCallback] = None,
        on_stderr: Optional[OutputCallback] = None,
        check: bool = False,
    ) -> ExecResult:
        """Wait for the process to exit and return its `ExecResult` (callbacks get live output)."""
        if self.exit_code is None:
            for ev in self.events():
                cb = on_stdout if ev.type == "stdout" else on_stderr
                if cb is not None:
                    maybe_await(cb(ev.data))
        if self.exit_code is None:  # stream ended without an exit event: ask for the final state
            info = self._cmds.get(self.pid)
            out = self._cmds._sbx._t.call("GET", self._cmds._p(f"{self.pid}/output"), idempotent=True)
            self.stdout, self.stderr = (
                str(out.get("stdout") or self.stdout),
                str(out.get("stderr") or self.stderr),
            )
            self.exit_code = info.exit_code if info.exit_code is not None else -1
            self.timed_out = info.timed_out
        res = ExecResult(
            stdout=self.stdout,
            stderr=self.stderr,
            exit_code=int(self.exit_code),
            timed_out=self.timed_out,
            pid=self.pid,
        )
        if check:
            res.raise_for_status()
        return res

    def info(self) -> ProcessInfo:
        return self._cmds.get(self.pid)

    def is_running(self) -> bool:
        return (self.info()).running

    def output(self) -> ExecResult:
        """Output so far (without waiting), as an `ExecResult` (``exit_code`` is -1 while running)."""
        out = self._cmds._sbx._t.call("GET", self._cmds._p(f"{self.pid}/output"), idempotent=True)
        code = out.get("exit_code")
        return ExecResult(
            stdout=str(out.get("stdout") or ""),
            stderr=str(out.get("stderr") or ""),
            exit_code=-1 if code is None else int(code),
            timed_out=bool(out.get("timed_out")),
            pid=self.pid,
            raw=out,
        )

    def send_stdin(self, data: Union[str, bytes]) -> None:
        """Write to the process's standard input (start it with ``stdin=True``)."""
        self._cmds.send_stdin(self.pid, data)

    def close_stdin(self) -> None:
        self._cmds.close_stdin(self.pid)

    def kill(self, *, signal: str = "SIGKILL") -> bool:
        """Stop the process (``SIGKILL`` by default; ``SIGTERM``/``SIGINT`` to ask it to exit).

        Returns False if it had already exited.
        """
        return self._cmds.kill(self.pid, signal=signal)
