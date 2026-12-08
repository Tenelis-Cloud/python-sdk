"""Code interpreter, desktop, git and process sessions for a sandbox."""

from __future__ import annotations

import urllib.parse
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional

from .._async_helpers import maybe_await, sleep
from .._results import CodeResult

if TYPE_CHECKING:
    from .sandbox import AsyncSandbox

LANGUAGES = ("python", "javascript", "typescript", "bash", "r", "java")


def _q(s: str) -> str:
    return urllib.parse.quote(s, safe="")


class AsyncCodeInterpreter:
    """Stateful code execution (``sandbox.code``): variables and imports persist per context.

    Languages: ``python`` (default), ``javascript``, ``typescript``, ``bash``, plus ``r`` and
    ``java`` in templates that ship those runtimes (otherwise `LanguageUnavailableError`).

    Example:
        await sandbox.code.run("import pandas as pd; df = pd.read_csv('/workspace/sales.csv')")
        chart = await sandbox.code.run("df.plot(); import matplotlib.pyplot as plt; plt.show()")
        chart.results[0].save("chart.png")
        print((await sandbox.code.run("[1, 2, 3].map(x => x * 2)", language="javascript")).result)
    """

    def __init__(self, sandbox: "AsyncSandbox") -> None:
        self._sbx = sandbox

    def _p(self, op: str) -> str:
        return f"/v1/sandboxes/{self._sbx.sandbox_id}/{op}"

    async def run(
        self,
        code: str,
        *,
        language: str = "python",
        context_id: str = "default",
        cwd: str = "",
        timeout: Optional[float] = 300,
        check: bool = False,
        on_result: Optional[Callable[[CodeResult], Any]] = None,
    ) -> CodeResult:
        """Run ``code`` and return a `CodeResult` (``stdout``, ``result``, ``error``, rich ``results``)."""
        body: Dict[str, Any] = {
            "code": code,
            "context_id": context_id or "default",
            "language": language,
        }
        if cwd:
            body["cwd"] = cwd
        res = CodeResult.from_response(await self._sbx._t.call("POST", self._p("code/run"), json=body, timeout=timeout))
        if on_result is not None:
            await maybe_await(on_result(res))
        if check:
            res.raise_for_status()
        return res

    # Backwards-compatible name used by earlier releases.
    async def run_code(
        self,
        code: str,
        *,
        context_id: str = "default",
        cwd: str = "",
        language: str = "python",
    ) -> CodeResult:
        return await self.run(code, language=language, context_id=context_id, cwd=cwd)

    async def create_context(self, *, context_id: str = "", language: str = "python", cwd: str = "/workspace") -> Dict[str, Any]:
        """Create a named context (separate variables) for ``language``; returns ``{"context_id", ...}``."""
        return await self._sbx._t.call(
            "POST",
            self._p("interpreter/contexts"),
            json={"context_id": context_id, "language": language, "cwd": cwd},
        )

    async def list_contexts(self) -> List[Dict[str, Any]]:
        return list((await self._sbx._t.call("GET", self._p("interpreter/contexts"), idempotent=True)).get("contexts", []) or [])

    async def delete_context(self, context_id: str) -> None:
        await self._sbx._t.call("DELETE", self._p(f"interpreter/contexts/{_q(context_id)}"))


class AsyncDesktop:
    """Drive the Linux desktop of an ``agent-desktop-4g`` sandbox (``sandbox.desktop``).

    Example:
        await sandbox.desktop.launch("https://example.com")
        png = await sandbox.desktop.screenshot()
        w, h = await sandbox.desktop.screen_size()
        await sandbox.desktop.double_click(w // 2, h // 2)
    """

    def __init__(self, sandbox: "AsyncSandbox") -> None:
        self._sbx = sandbox

    def _p(self, op: str) -> str:
        return f"/v1/sandboxes/{self._sbx.sandbox_id}/desktop/{op}"

    async def _post(self, op: str, body: Dict[str, Any]) -> Any:
        return await self._sbx._t.call("POST", self._p(op), json=body)

    async def screenshot(self, *, format: str = "png") -> bytes:
        """The current screen as PNG bytes."""
        return (await self._sbx._t.request("GET", self._p("screenshot"), params={"format": format}, idempotent=True)).content

    async def screen_size(self) -> "tuple[int, int]":
        res = await self._sbx._t.call("GET", self._p("screen"), idempotent=True)
        return int(res.get("width", 0)), int(res.get("height", 0))

    async def set_screen_size(self, width: int, height: int) -> Dict[str, Any]:
        """Change the display resolution. This restarts the desktop session (open apps are closed)."""
        return await self._sbx._t.call("PUT", self._p("screen"), json={"width": int(width), "height": int(height)}, timeout=120)

    async def cursor_position(self) -> "tuple[int, int]":
        res = await self._sbx._t.call("GET", self._p("cursor"), idempotent=True)
        return int(res.get("x", 0)), int(res.get("y", 0))

    async def click(
        self,
        x: Optional[int] = None,
        y: Optional[int] = None,
        *,
        button: str = "left",
        clicks: int = 1,
    ) -> None:
        """Click at ``(x, y)`` (or at the current cursor position)."""
        body: Dict[str, Any] = {"button": button, "clicks": clicks}
        if x is not None and y is not None:
            body["x"], body["y"] = x, y
        else:
            body["x"], body["y"] = await self.cursor_position()
        await self._post("click", body)

    async def left_click(self, x: Optional[int] = None, y: Optional[int] = None) -> None:
        await self.click(x, y, button="left")

    async def right_click(self, x: Optional[int] = None, y: Optional[int] = None) -> None:
        await self.click(x, y, button="right")

    async def middle_click(self, x: Optional[int] = None, y: Optional[int] = None) -> None:
        await self.click(x, y, button="middle")

    async def double_click(self, x: Optional[int] = None, y: Optional[int] = None) -> None:
        await self.click(x, y, clicks=2)

    async def move(self, x: int, y: int) -> None:
        """Move the mouse to ``(x, y)``."""
        await self._post("move", {"x": x, "y": y})

    move_mouse = move

    async def mouse_press(self, button: str = "left") -> None:
        await self._post("mouse", {"action": "press", "button": button})

    async def mouse_release(self, button: str = "left") -> None:
        await self._post("mouse", {"action": "release", "button": button})

    async def drag(self, from_x: int, from_y: int, to_x: int, to_y: int, *, button: str = "left") -> None:
        await self._post(
            "drag",
            {
                "from_x": from_x,
                "from_y": from_y,
                "to_x": to_x,
                "to_y": to_y,
                "button": button,
            },
        )

    async def scroll(
        self,
        direction: str = "down",
        *,
        clicks: int = 3,
        x: Optional[int] = None,
        y: Optional[int] = None,
    ) -> None:
        body: Dict[str, Any] = {"direction": direction, "clicks": clicks}
        if x is not None and y is not None:
            body["x"], body["y"] = x, y
        await self._post("scroll", body)

    async def type(self, text: str, *, delay_ms: int = 12) -> None:
        """Type text as keystrokes."""
        await self._post("type", {"text": text, "delay_ms": delay_ms})

    write = type

    async def key(self, key: str) -> None:
        """Press a key or chord, e.g. ``"Return"``, ``"ctrl+l"``, ``"alt+Tab"``."""
        await self._post("key", {"key": key})

    press = key

    async def launch(self, app: str = "", *, url: str = "") -> Dict[str, Any]:
        """Start a GUI application (``launch("chromium")``, any shell command) or open a URL in the browser."""
        if not url and "://" in (app or "") and " " not in app:
            app, url = "", app
        if not app and not url:
            raise ValueError("pass an application/command or a url")
        return await self._post("launch", {"url": url, "command": app})

    async def open(self, target: str) -> Dict[str, Any]:
        """Open a file or URL with its default application (``xdg-open``)."""
        return await self._post("open", {"target": target})

    async def windows(self, app: str = "") -> List[Dict[str, Any]]:
        """Open windows: ``[{"id", "title", "app"}]`` (optionally only those of ``app``)."""
        res = await self._sbx._t.call("GET", self._p("windows"), params={"app": app or None}, idempotent=True)
        return list(res.get("windows", []) or [])

    async def focus_window(self, window_id: str) -> None:
        await self._sbx._t.call("POST", self._p(f"windows/{_q(window_id)}/focus"), json={})

    async def wait(self, ms: int) -> None:
        """Pause between actions (lets the UI settle)."""
        await sleep(ms / 1000)

    async def stream_url(self, *, expires_in_minutes: int = 60, private: bool = True) -> str:
        """A signed noVNC link to watch (and control) the desktop live in a browser."""
        res = await self._sbx._t.call(
            "GET",
            self._p("stream"),
            params={"expires_in_minutes": expires_in_minutes, "private": private},
        )
        return str(res.get("stream_url") or "")

    async def cdp(
        self,
        *,
        url: str = "about:blank",
        expires_in_minutes: int = 60,
        private: bool = True,
    ) -> Dict[str, Any]:
        """Chrome DevTools Protocol endpoint (for Playwright/Puppeteer) and signed live-view URL."""
        return await self._sbx._t.call(
            "GET",
            self._p("cdp"),
            params={
                "url": url,
                "expires_in_minutes": expires_in_minutes,
                "private": private,
            },
        )


class AsyncGit:
    """Git operations in a sandbox (``sandbox.git``)."""

    def __init__(self, sandbox: "AsyncSandbox") -> None:
        self._sbx = sandbox

    def _p(self, op: str) -> str:
        return f"/v1/sandboxes/{self._sbx.sandbox_id}/git/{op}"

    async def clone(
        self,
        url: str,
        path: str = "/workspace/repo",
        *,
        branch: str = "",
        depth: int = 0,
        username: str = "",
        password: str = "",
    ) -> Dict[str, Any]:
        """Clone a repository. For private repos pass ``username``/``password`` (a token works as password)."""
        return await self._sbx._t.call(
            "POST",
            self._p("clone"),
            json={
                "url": url,
                "path": path,
                "branch": branch,
                "depth": depth,
                "username": username,
                "password": password,
            },
            timeout=600,
        )

    async def status(self, path: str = "/workspace") -> Dict[str, Any]:
        return await self._sbx._t.call("GET", self._p("status"), params={"path": path}, idempotent=True)

    async def add(self, files: Optional[List[str]] = None, path: str = "/workspace") -> Dict[str, Any]:
        return await self._sbx._t.call("POST", self._p("add"), json={"path": path, "files": files or ["."]})

    async def commit(
        self,
        message: str,
        path: str = "/workspace",
        author_name: str = "",
        author_email: str = "",
    ) -> Dict[str, Any]:
        return await self._sbx._t.call(
            "POST",
            self._p("commit"),
            json={
                "path": path,
                "message": message,
                "author_name": author_name,
                "author_email": author_email,
            },
        )

    async def push(
        self,
        path: str = "/workspace",
        remote: str = "origin",
        branch: str = "",
        username: str = "",
        password: str = "",
    ) -> Dict[str, Any]:
        return await self._sbx._t.call(
            "POST",
            self._p("push"),
            json={
                "path": path,
                "remote": remote,
                "branch": branch,
                "username": username,
                "password": password,
            },
            timeout=600,
        )

    async def pull(
        self,
        path: str = "/workspace",
        remote: str = "origin",
        branch: str = "",
        username: str = "",
        password: str = "",
    ) -> Dict[str, Any]:
        return await self._sbx._t.call(
            "POST",
            self._p("pull"),
            json={
                "path": path,
                "remote": remote,
                "branch": branch,
                "username": username,
                "password": password,
            },
            timeout=600,
        )

    async def branches(self, path: str = "/workspace") -> Dict[str, Any]:
        return await self._sbx._t.call("GET", self._p("branches"), params={"path": path}, idempotent=True)

    async def checkout(self, branch: str, path: str = "/workspace", *, create: bool = False) -> Dict[str, Any]:
        return await self._sbx._t.call(
            "POST",
            self._p("checkout"),
            json={"path": path, "branch": branch, "create": create},
        )


class AsyncProcessSessions:
    """Named shell sessions whose commands keep running and can be tailed (``sandbox.sessions``)."""

    def __init__(self, sandbox: "AsyncSandbox") -> None:
        self._sbx = sandbox

    def _p(self, op: str = "") -> str:
        return f"/v1/sandboxes/{self._sbx.sandbox_id}/sessions" + (f"/{op}" if op else "")

    async def create(self, session_id: str = "") -> Dict[str, Any]:
        return await self._sbx._t.call("POST", self._p(), json={"session_id": session_id})

    async def list(self) -> List[Dict[str, Any]]:
        return list((await self._sbx._t.call("GET", self._p(), idempotent=True)).get("sessions", []) or [])

    async def exec(
        self,
        session_id: str,
        command: str,
        *,
        async_mode: bool = True,
        cwd: str = "/workspace",
        env: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        return await self._sbx._t.call(
            "POST",
            self._p(f"{_q(session_id)}/exec"),
            json={
                "command": command,
                "async": async_mode,
                "cwd": cwd,
                "env": env or {},
            },
        )

    async def logs(self, session_id: str, cmd_id: str, *, offset: int = 0) -> Dict[str, Any]:
        return await self._sbx._t.call(
            "GET",
            self._p(f"{_q(session_id)}/commands/{_q(cmd_id)}/logs"),
            params={"offset": offset},
            idempotent=True,
        )

    async def delete(self, session_id: str) -> None:
        await self._sbx._t.call("DELETE", self._p(_q(session_id)))
