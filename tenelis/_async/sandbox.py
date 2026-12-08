"""The `AsyncSandbox` class: create, connect and control a Tenelis sandbox from async code.

This file is the source of truth: ``tenelis/_sync/sandbox.py`` (`Sandbox`) is generated from it by
``scripts/unasync.py``. Edit here, then run ``python3 scripts/unasync.py``.
"""

from __future__ import annotations

import json
import shlex
import time
import urllib.parse
from dataclasses import asdict
from typing import Any, AsyncIterator, Callable, Dict, List, Literal, Optional, Sequence, Union, overload

from .._async_helpers import sleep
from .._config import ClientConfig, resolve_config
from .._errors import NotFoundError, SandboxNotFoundError, TenelisError
from .._results import BuildLogEvent, CodeResult, ExecResult
from .._transport_async import AsyncTransport, shared_async_transport
from .._utils import SecretRule, VolumeMount, hybridmethod
from ..models import GetSandboxDetailsResponse, SandboxSummary
from ..toolbox import Image
from .commands import AsyncCommandHandle, AsyncCommands, OutputCallback
from .filesystem import AsyncFilesystem
from .lsp import AsyncLspServer
from .pty import AsyncPty
from .tools import AsyncCodeInterpreter, AsyncDesktop, AsyncGit, AsyncProcessSessions

_DEFAULT_CONFIG: Optional[ClientConfig] = None


def set_default_config(config: Optional[ClientConfig]) -> None:
    """Use ``config`` for every call that does not pass its own (``None`` restores env defaults)."""
    global _DEFAULT_CONFIG
    _DEFAULT_CONFIG = config


def _cfg(
    config: Optional[ClientConfig] = None,
    api_key: Optional[str] = None,
    api_url: Optional[str] = None,
) -> ClientConfig:
    return resolve_config(config or _DEFAULT_CONFIG, api_key=api_key, api_url=api_url)


class AsyncSandboxPaginator:
    """Iterate sandboxes page by page (``GET /v1/sandboxes?paginated=true``)."""

    def __init__(
        self,
        t: AsyncTransport,
        *,
        limit: int = 50,
        state: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
        name: Optional[str] = None,
    ) -> None:
        self._t = t
        self._limit = limit
        self._state = state
        self._metadata = metadata or {}
        self._name = name
        self.next_token: Optional[str] = None
        self.has_next = True
        self.total: Optional[int] = None

    async def next_page(self) -> List[SandboxSummary]:
        if not self.has_next:
            return []
        params: Dict[str, Any] = {
            "paginated": True,
            "limit": self._limit,
            "state": self._state,
            "next_token": self.next_token,
            "name": self._name,
        }
        for k, v in self._metadata.items():
            params[f"metadata.{k}"] = v
        res = await self._t.call("GET", "/v1/sandboxes", params=params, idempotent=True)
        items = [SandboxSummary(i) for i in res.get("items", []) or []]
        self.next_token = res.get("next_token") or None
        self.has_next = bool(res.get("has_more")) and bool(self.next_token)
        self.total = res.get("total")
        return items

    async def __aiter__(self) -> AsyncIterator[SandboxSummary]:
        while self.has_next:
            for item in await self.next_page():
                yield item


class AsyncSandbox:
    """A Tenelis sandbox: a Firecracker microVM with its own kernel.

    Example:
        async with await AsyncSandbox.create() as sandbox:
            result = await sandbox.run('echo "Hello from Tenelis!"')
            print(result.stdout)

    Attributes:
        sandbox_id: The sandbox ID.
        fs: Files (`AsyncFilesystem`): read, write, upload, download, search, watch.
        commands: Processes (`AsyncCommands`): run, background, stdin, kill.
        pty: Interactive terminals (`AsyncPty`).
        code: Stateful code execution in several languages (`AsyncCodeInterpreter`).
        desktop: GUI control for desktop templates (`AsyncDesktop`).
        git: Git operations (`AsyncGit`).
        sessions: Named shell sessions (`AsyncProcessSessions`).
    """

    def __init__(
        self,
        sandbox_id: str,
        *,
        config: Optional[ClientConfig] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        volumes: Optional[List[VolumeMount]] = None,
    ) -> None:
        self._sandbox_id = sandbox_id
        self._config = _cfg(config, api_key, api_url)
        self._t: AsyncTransport = shared_async_transport(self._config)
        self._volumes: List[VolumeMount] = list(volumes or [])
        self.fs = AsyncFilesystem(self)
        self.commands = AsyncCommands(self)
        self.pty = AsyncPty(self)
        self.code = AsyncCodeInterpreter(self)
        self.desktop = AsyncDesktop(self)
        self.git = AsyncGit(self)
        self.sessions = AsyncProcessSessions(self)

    # -- identity and configuration ---------------------------------------------------------
    @property
    def sandbox_id(self) -> str:
        return self._sandbox_id

    @property
    def id(self) -> str:
        return self._sandbox_id

    @property
    def config(self) -> ClientConfig:
        return self._config

    @property
    def api_url(self) -> str:
        return self._config.base_url

    @property
    def api_key(self) -> str:
        return self._config.api_key

    @property
    def code_interpreter(self) -> AsyncCodeInterpreter:
        """Alias of ``code`` (earlier releases)."""
        return self.code

    def __repr__(self) -> str:
        return f"AsyncSandbox({self._sandbox_id!r})"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, AsyncSandbox) and other._sandbox_id == self._sandbox_id

    def __hash__(self) -> int:
        return hash(self._sandbox_id)

    @classmethod
    def _transport_for(
        cls,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> AsyncTransport:
        cfg = _cfg(config, api_key, api_url)
        cfg.require_key()
        return shared_async_transport(cfg)

    async def __aenter__(self) -> "AsyncSandbox":
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.kill()

    # -- lifecycle --------------------------------------------------------------------------
    @classmethod
    async def create(
        cls,
        template: Optional[str] = None,
        *,
        name: Optional[str] = None,
        reuse_existing: bool = False,
        image: Optional[Union[Image, Dict[str, Any]]] = None,
        image_id: Optional[str] = None,
        on_build_log: Optional[Callable[[BuildLogEvent], Any]] = None,
        cpu_count: int = 0,
        memory_mb: int = 0,
        disk_mb: int = 0,
        timeout: int = 300,
        idle_timeout: int = 0,
        max_lifetime: int = 0,
        auto_pause: bool = True,
        auto_resume: bool = True,
        auto_archive_minutes: int = 0,
        auto_delete_minutes: int = 0,
        env_vars: Optional[Dict[str, str]] = None,
        metadata: Optional[Dict[str, str]] = None,
        secret_names: Optional[List[str]] = None,
        exit_snapshot: bool = False,
        private_preview: bool = False,
        region: Optional[str] = None,
        managed_services: bool = False,
        snapshot_id: Optional[str] = None,
        proxy_id: Optional[str] = None,
        desktop_resolution: Optional["tuple[int, int]"] = None,
        deny_all: bool = False,
        allowed_domains: Optional[List[str]] = None,
        allowed_cidrs: Optional[List[str]] = None,
        denied_cidrs: Optional[List[str]] = None,
        allow_private_cidrs: Optional[List[str]] = None,
        approval_domains: Optional[List[str]] = None,
        approval_webhook: str = "",
        http_rules: Optional[List[Dict[str, Any]]] = None,
        max_request_bytes: int = 0,
        max_response_bytes: int = 0,
        secrets: Optional[Sequence[Union[SecretRule, Dict[str, Any]]]] = None,
        call_budget: int = 0,
        inspect_l7: bool = False,
        volumes: Optional[Sequence[Union[VolumeMount, Dict[str, Any]]]] = None,
        bucket_mounts: Optional[List[Any]] = None,
        idempotency_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> "AsyncSandbox":
        """Create a sandbox and return it once it is running.

        Base it on a ``template`` (default ``"agent-4g"``: Ubuntu with Python, Node.js and git), a
        declarative ``image`` (built and cached on first use; ``on_build_log`` streams the build
        output) or the ``image_id`` of an image built earlier.

        Common options:
            name: Unique name in your project. With ``reuse_existing=True`` an existing sandbox with
                this name is returned (resumed if paused) instead of failing with `NameTakenError`.
            timeout: Idle seconds before the sandbox auto-pauses (memory is kept). ``auto_pause=False``
                deletes it instead.
            cpu_count / memory_mb / disk_mb: Override the template's machine shape.
            env_vars / metadata: Environment for every command / your own tags (``list(metadata=...)``).
            secrets / allowed_domains / approval_domains: Zero-secret credential broker and egress policy.
            volumes: Persistent volumes mounted into the VM.
            config: A `ClientConfig` (API key, URL, timeouts, retries, proxy).
        """
        cfg = _cfg(config, api_key, api_url)
        t = cls._transport_for(config=cfg)
        if image is not None and image_id:
            raise ValueError("pass either image= or image_id=, not both")
        if image is not None and on_build_log is not None:
            from .client import AsyncTenelis

            built = await AsyncTenelis(config=cfg).images.build(image, on_log=on_build_log)
            image_id, image = str(built.get("image_id") or built.get("id") or ""), None
        norm_volumes: List[VolumeMount] = []
        for v in volumes or []:
            norm_volumes.append(
                v
                if isinstance(v, VolumeMount)
                else VolumeMount(
                    volume_id=v["volume_id"],
                    mount_path=v.get("mount_path", "/workspace"),
                    read_only=bool(v.get("read_only", False)),
                )
            )

        payload: Dict[str, Any] = {
            "timeout": timeout,
            "autoPause": auto_pause,
            "auto_resume": auto_resume,
        }
        if template:
            payload["templateID"] = template
        elif image is None and not image_id:
            payload["templateID"] = "agent-4g"
        if image is not None:
            payload["image"] = image.to_dict() if isinstance(image, Image) else dict(image)
        if image_id:
            payload["image_id"] = image_id
        if name:
            payload["name"] = name
            if reuse_existing:
                payload["reuse_existing"] = True
        optional = {
            "cpu_count": cpu_count,
            "memory_mb": memory_mb,
            "disk_mb": disk_mb,
            "auto_archive_minutes": auto_archive_minutes,
            "auto_delete_minutes": auto_delete_minutes,
            "idle_timeout": idle_timeout,
            "max_lifetime": max_lifetime,
        }
        payload.update({k: v for k, v in optional.items() if v and v > 0})
        if secret_names:
            payload["secret_names"] = list(secret_names)
        for flag, key in (
            (exit_snapshot, "exit_snapshot"),
            (private_preview, "private_preview"),
            (managed_services, "managed_services"),
        ):
            if flag:
                payload[key] = True
        for val, key in (
            (region, "region"),
            (snapshot_id, "snapshot_id"),
            (proxy_id, "proxy_id"),
        ):
            if val:
                payload[key] = val
        if desktop_resolution:
            payload["desktop"] = {
                "width": int(desktop_resolution[0]),
                "height": int(desktop_resolution[1]),
            }
        if bucket_mounts:
            payload["bucket_mounts"] = [b.to_dict() if hasattr(b, "to_dict") else b for b in bucket_mounts]
        if env_vars:
            payload["envVars"] = env_vars
        if metadata:
            payload["metadata"] = metadata
        if (
            deny_all
            or allowed_domains is not None
            or allowed_cidrs
            or denied_cidrs
            or allow_private_cidrs
            or approval_domains
            or approval_webhook
            or http_rules
            or max_request_bytes > 0
            or max_response_bytes > 0
            or secrets
            or call_budget > 0
            or inspect_l7
        ):
            broker: Dict[str, Any] = {
                "allowed_domains": allowed_domains or [],
                "inspect_l7": inspect_l7,
                "call_budget": call_budget,
                "secrets": [asdict(s) if isinstance(s, SecretRule) else s for s in (secrets or [])],
            }
            extras = {
                "deny_all": deny_all or None,
                "allowed_cidrs": allowed_cidrs,
                "denied_cidrs": denied_cidrs,
                "allow_private_cidrs": allow_private_cidrs,
                "approval_domains": approval_domains,
                "approval_webhook": approval_webhook or None,
                "http_rules": http_rules,
                "max_request_bytes": max_request_bytes or None,
                "max_response_bytes": max_response_bytes or None,
            }
            broker.update({k: v for k, v in extras.items() if v})
            payload["broker"] = broker

        headers = {"Idempotency-Key": idempotency_key} if idempotency_key else None
        created = await t.call(
            "POST",
            "/v1/sandboxes",
            json=payload,
            headers=headers,
            idempotent=bool(idempotency_key),
            timeout=900 if image is not None else 120,
        )
        sid = created.get("sandboxID") or created.get("sandbox_id")
        if not sid:
            raise TenelisError(
                f"create returned no sandbox id: {created}",
                reason="internal_error",
                body=created,
            )
        inst = cls(sid, config=cfg, volumes=norm_volumes)
        if norm_volumes:
            await inst._hydrate_volumes()
        return inst

    @classmethod
    async def connect(
        cls,
        sandbox_id: str,
        *,
        timeout: int = 300,
        config: Optional[ClientConfig] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> "AsyncSandbox":
        """Attach to an existing sandbox, resuming it first if it is paused.

        ``timeout`` resets the sandbox's idle timeout (seconds) from now.
        """
        cfg = _cfg(config, api_key, api_url)
        t = cls._transport_for(config=cfg)
        await t.call(
            "POST",
            f"/v1/sandboxes/{urllib.parse.quote(sandbox_id, safe='')}/connect",
            json={"timeout": int(timeout)},
            timeout=120,
        )
        return cls(sandbox_id, config=cfg)

    @classmethod
    async def find(
        cls,
        name: str,
        *,
        config: Optional[ClientConfig] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> Optional["AsyncSandbox"]:
        """The running or paused sandbox with this ``name``, or ``None``."""
        cfg = _cfg(config, api_key, api_url)
        items = await cls.list(name=name, config=cfg)
        for item in items:
            if item.get("name") in (None, name) and item.get("sandboxID"):
                return cls(str(item["sandboxID"]), config=cfg)
        return None

    @classmethod
    async def list(
        cls,
        *,
        state: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
        name: Optional[str] = None,
        limit: int = 1000,
        config: Optional[ClientConfig] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> List[SandboxSummary]:
        """Your project's sandboxes, optionally filtered by ``state`` (running/paused), ``metadata`` or ``name``."""
        pager = AsyncSandboxPaginator(
            cls._transport_for(api_url, api_key, config),
            limit=min(limit, 200),
            state=state,
            metadata=metadata,
            name=name,
        )
        out: List[SandboxSummary] = []
        async for item in pager:
            out.append(item)
            if len(out) >= limit:
                break
        return out

    @classmethod
    def list_paginated(
        cls,
        *,
        limit: int = 50,
        state: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
        name: Optional[str] = None,
        config: Optional[ClientConfig] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> AsyncSandboxPaginator:
        """A paginator (``async for item in pager`` or ``await pager.next_page()``)."""
        return AsyncSandboxPaginator(
            cls._transport_for(api_url, api_key, config),
            limit=limit,
            state=state,
            metadata=metadata,
            name=name,
        )

    async def info(self) -> GetSandboxDetailsResponse:
        """Live metadata: status, template, resources, network policy, lifecycle, cost so far."""
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}", idempotent=True)

    async def is_running(self) -> bool:
        """True while the sandbox is running (not paused, standby or deleted)."""
        try:
            return str((await self.info()).get("status") or "") in (
                "running",
                "active",
                "",
            )
        except SandboxNotFoundError:
            return False

    async def wait(
        self,
        until: str = "running",
        *,
        timeout: float = 120,
        poll_interval: float = 1.0,
    ) -> GetSandboxDetailsResponse:
        """Wait until the sandbox reaches ``until`` (``"running"``, ``"paused"``, ``"deleted"``...)."""
        deadline = time.monotonic() + timeout
        last: Any = None
        while True:
            try:
                last = await self.info()
                status = str(last.get("status") or "")
            except NotFoundError:
                status = "deleted"
            if status == until:
                return last if last is not None else GetSandboxDetailsResponse({"status": status})
            if time.monotonic() >= deadline:
                raise TenelisError(
                    f"sandbox {self.sandbox_id} is {status!r}, not {until!r}, after {timeout}s",
                    reason="timeout",
                )
            await sleep(poll_interval)

    @hybridmethod
    async def kill(self, *, sync_volumes: bool = True) -> None:
        """Delete the sandbox, first saving writable mounted volumes.

        Also callable on the class: ``await AsyncSandbox.kill("sandbox-id")``. If saving a volume
        fails, the sandbox is not deleted (`TenelisError` with reason ``volume_sync_failed``).
        """
        if sync_volumes and self._volumes:
            try:
                await self.sync_volumes()
            except Exception as e:
                raise TenelisError(
                    f"sandbox {self.sandbox_id} was not deleted because saving its volumes failed: {e}. "
                    "Retry sync_volumes() then kill(), or kill(sync_volumes=False) to discard changes.",
                    reason="volume_sync_failed",
                    body={"sandbox_id": self.sandbox_id},
                ) from e
        try:
            await self._t.request("DELETE", f"/v1/sandboxes/{self.sandbox_id}", timeout=60)
        except SandboxNotFoundError:
            pass

    @kill.classmethod_variant  # type: ignore[no-redef]
    async def kill(
        cls,
        sandbox_id: str,
        *,
        config: Optional[ClientConfig] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> None:
        await cls(sandbox_id, config=_cfg(config, api_key, api_url)).kill(sync_volumes=False)  # type: ignore[operator]

    async def destroy(self) -> Dict[str, Any]:
        """Delete the sandbox and return its final usage (``cost_usd``, ``uptime_ms``, ...)."""
        return await self._t.call("DELETE", f"/v1/sandboxes/{self.sandbox_id}")

    # -- commands and code ------------------------------------------------------------------
    async def exec(
        self,
        command: str,
        *,
        cwd: Optional[str] = None,
        env: Optional[Dict[str, str]] = None,
        user: Optional[str] = None,
        name: Optional[str] = None,
        ttl_seconds: Optional[int] = None,
        timeout: Optional[int] = 60,
    ) -> Dict[str, Any]:
        """Run a command and return the raw API response. Most code wants `run()`."""
        body: Dict[str, Any] = {"command": command}
        for key, val in (
            ("cwd", cwd),
            ("env", env),
            ("user", user),
            ("name", name),
            ("ttl_seconds", ttl_seconds),
        ):
            if val:
                body[key] = val
        if timeout:
            body["timeout_seconds"] = int(timeout)
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/exec",
            json=body,
            timeout=(int(timeout) + 30) if timeout else 3600,
            idempotent=bool(name),
        )

    @overload
    async def run(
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
        name: Optional[str] = None,
    ) -> ExecResult: ...

    @overload
    async def run(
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
        name: Optional[str] = None,
    ) -> "AsyncCommandHandle": ...

    @overload
    async def run(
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
        name: Optional[str] = None,
    ) -> Union[ExecResult, "AsyncCommandHandle"]: ...

    async def run(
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
        name: Optional[str] = None,
    ) -> Union[ExecResult, AsyncCommandHandle]:
        """Run a shell command and wait for it to finish.

        Returns an `ExecResult` (``stdout``, ``stderr``, ``exit_code``, ``ok``, ``output``,
        ``timed_out``). A non-zero exit code is returned, not raised; ``check=True`` raises
        `CommandError`. ``timeout`` (seconds, default 60, ``None`` = no limit) kills the command.

        Live output: pass ``on_stdout=print`` (and/or ``on_stderr``). Background: pass
        ``background=True`` to get an `AsyncCommandHandle` at once (``wait()``, ``kill()``,
        ``send_stdin()``, ``async for event in handle``).

        Example:
            res = await sandbox.run("pytest -q", cwd="/workspace/app", env={"CI": "1"}, timeout=90)
            server = await sandbox.run("python3 -m http.server 8000", background=True)
        """
        if background or on_stdout is not None or on_stderr is not None or stdin:
            return await self.commands.run(
                command,
                cwd=cwd,
                env=env,
                user=user,
                timeout=timeout,
                check=check,
                background=background,
                on_stdout=on_stdout,
                on_stderr=on_stderr,
                stdin=stdin,
            )
        res = ExecResult.from_response(await self.exec(command, cwd=cwd, env=env, user=user, name=name, timeout=timeout))
        if check:
            res.raise_for_status()
        return res

    async def run_code(
        self,
        code: str,
        *,
        language: str = "python",
        context_id: str = "default",
        cwd: str = "",
        timeout: Optional[float] = 300,
        check: bool = False,
    ) -> CodeResult:
        """Run code in a stateful interpreter (variables persist between calls, like notebook cells).

        ``language``: ``python`` (default), ``javascript``, ``typescript``, ``bash``; ``r`` and
        ``java`` where the template has them. Returns a `CodeResult`: ``stdout``, ``result`` (last
        expression), ``error`` (traceback), rich ``results`` (charts, tables, HTML) and ``text``.

        Example:
            await sandbox.run_code("import statistics\\nprices = [19.99, 24.50, 22.10]")
            print((await sandbox.run_code("round(statistics.mean(prices), 2)")).result)   # 22.2
        """
        return await self.code.run(
            code,
            language=language,
            context_id=context_id,
            cwd=cwd,
            timeout=timeout,
            check=check,
        )

    async def exec_stream(
        self,
        command: str,
        *,
        cwd: str = "",
        env: Optional[Dict[str, str]] = None,
        timeout: Optional[float] = None,
    ) -> AsyncIterator[Dict[str, Any]]:
        """Yield raw ``stdout``/``stderr``/``exit`` events while a command runs (prefer ``run(on_stdout=...)``)."""
        async for ev in self._t.sse(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/exec/stream",
            json={"command": command, "cwd": cwd, "env": env or {}},
            timeout=timeout,
        ):
            if isinstance(ev.data, dict):
                yield ev.data

    # -- file shortcuts ---------------------------------------------------------------------
    async def write(self, path: str, content: Union[str, bytes]) -> Any:
        """Shortcut for ``fs.write(path, content)``."""
        return await self.fs.write(path, content)

    async def read(self, path: str) -> str:
        """Shortcut for reading a UTF-8 text file (``fs.read_text(path)``)."""
        return await self.fs.read_text(path)

    async def read_bytes(self, path: str) -> bytes:
        """Shortcut for ``fs.read(path)``."""
        return await self.fs.read(path)

    # -- volumes mounted at create ----------------------------------------------------------
    async def _hydrate_volumes(self) -> None:
        for vm in self._volumes:
            archive = await self.export_volume(vm.volume_id, config=self._config)
            tmp_tar = f"/tmp/_vol_{vm.volume_id}.tar.gz"
            q_mount, q_tar = shlex.quote(vm.mount_path), shlex.quote(tmp_tar)
            await self.fs.write(tmp_tar, archive)
            cmd = (
                f"(mkdir -p {q_mount} 2>/dev/null || sudo mkdir -p {q_mount}) && "
                f"(sudo chown -R $(id -u):$(id -g) {q_mount} 2>/dev/null || true) && "
                f"tar -xzf {q_tar} -C {q_mount} && rm -f {q_tar}"
            )
            if vm.read_only:
                cmd += f" && (sudo chown -R root:root {q_mount} 2>/dev/null || true) && (sudo chmod -R a-w {q_mount} 2>/dev/null || chmod -R a-w {q_mount})"
            res = await self.run(cmd, timeout=600)
            if not res.ok:
                raise TenelisError(
                    f"failed to mount volume {vm.volume_id} at {vm.mount_path}: {res.stderr}",
                    reason="volume_mount_failed",
                )

    async def sync_volumes(self) -> List[Dict[str, Any]]:
        """Save every writable mounted volume back to persistent storage."""
        results: List[Dict[str, Any]] = []
        for vm in self._volumes:
            if vm.read_only:
                continue
            archive = await self.export_dir(vm.mount_path)
            res = await self.import_volume(
                vm.volume_id,
                archive,
                replace=True,
                config=self._config,
            )
            results.append({"volume_id": vm.volume_id, "mount_path": vm.mount_path, **res})
        return results

    async def export_dir(self, remote_path: str = "/workspace") -> bytes:
        """A directory inside the sandbox as ``.tar.gz`` bytes."""
        resp = await self._t.request(
            "GET",
            f"/v1/sandboxes/{self.sandbox_id}/files/archive",
            params={"path": remote_path},
            idempotent=True,
            timeout=900,
        )
        return resp.content

    # -- agent harness streams --------------------------------------------------------------
    async def stream_agent_session(
        self,
        session_id: str,
        *,
        last_event_id: str = "",
        participant: str = "",
        role: str = "",
        timeout: Optional[float] = None,
    ) -> AsyncIterator[Dict[str, Any]]:
        """Stream live multiplayer SSE events for an agent harness session (``{"event","id","data"}``)."""
        params = {
            k: v
            for k, v in (
                ("last_event_id", last_event_id),
                ("participant", participant),
                ("role", role),
            )
            if v
        }
        path = f"/v1/sandboxes/{self.sandbox_id}/agent/sessions/{urllib.parse.quote(session_id, safe='')}/stream"
        async for ev in self._t.sse("GET", path, params=params or None, timeout=timeout):
            yield {"event": ev.event, "id": ev.id, "data": ev.data}

    async def reconnect_agent_stream(
        self,
        stream_id: str,
        *,
        last_event_id: str = "",
        timeout: Optional[float] = None,
    ) -> AsyncIterator[Dict[str, Any]]:
        """Reconnect to an agent response SSE stream after ``last_event_id``."""
        params = {"last_event_id": last_event_id} if last_event_id else None
        path = f"/v1/sandboxes/{self.sandbox_id}/agent/streams/{urllib.parse.quote(stream_id, safe='')}"
        async for ev in self._t.sse("GET", path, params=params, timeout=timeout):
            yield {"event": ev.event, "id": ev.id, "data": ev.data}

    # -- console-hosted sign-up and agent identity ------------------------------------------
    @classmethod
    async def _console(
        cls,
        path: str,
        body: Dict[str, Any],
        *,
        api_url: Optional[str] = None,
        console_url: Optional[str] = None,
    ) -> Any:
        cfg = ClientConfig.from_env(api_url=api_url, console_url=console_url)
        t = shared_async_transport(cfg)
        return await t.call("POST", cfg.console_base + path, json=body, timeout=30)

    @classmethod
    async def signup(
        cls,
        email: str,
        name: str = "",
        *,
        kind: str = "anonymous",
        console_url: Optional[str] = None,
        api_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Agent self-signup through the console: a 24-hour read-only key plus a claim URL for a human."""
        return await cls._console(
            "/v1/signup",
            {"email": email, "name": name, "type": kind},
            api_url=api_url,
            console_url=console_url,
        )

    @classmethod
    async def register_agent_identity(
        cls,
        *,
        kind: str = "anonymous",
        name: str = "",
        login_hint: str = "",
        refresh_token: str = "",
        api_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Register a WorkOS AuthKit agent identity with the console (``POST /agent/identity``)."""
        body: Dict[str, Any] = {"type": kind}
        for key, val in (
            ("name", name),
            ("login_hint", login_hint),
            ("refresh_token", refresh_token),
        ):
            if val:
                body[key] = val
        return await cls._console("/agent/identity", body, api_url=api_url)

    @classmethod
    async def start_agent_claim(
        cls,
        claim_token: str,
        *,
        kind: str = "email",
        login_hint: str = "",
        api_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Start the human claim flow for an anonymous agent identity."""
        body: Dict[str, Any] = {"type": kind, "claim_token": claim_token}
        if login_hint:
            body["login_hint"] = login_hint
        return await cls._console("/agent/identity/claim", body, api_url=api_url)

    @classmethod
    async def complete_agent_claim(cls, claim_token: str, user_code: str, *, api_url: Optional[str] = None) -> Dict[str, Any]:
        """Complete the human claim flow for an agent identity."""
        return await cls._console(
            "/agent/identity/claim/complete",
            {"claim_token": claim_token, "user_code": user_code},
            api_url=api_url,
        )

    @classmethod
    async def exchange_oauth_token(
        cls,
        assertion: str,
        *,
        grant_type: str = "urn:ietf:params:oauth:grant-type:jwt-bearer",
        api_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Exchange an RFC 7523 JWT-bearer assertion for a scoped Tenelis API key (console ``/oauth2/token``)."""
        return await cls._console(
            "/oauth2/token",
            {"grant_type": grant_type, "assertion": assertion},
            api_url=api_url,
        )

    # ======================================================================================
    # Everything below is the platform surface of a sandbox (volumes, snapshots, checkpoints,
    # mesh, previews, budgets, ...). Ported from the earlier client; signatures unchanged.
    # ======================================================================================

    @classmethod
    async def create_volume(
        cls,
        name: str = "",
        *,
        size_mb: int = 2048,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("POST", "/v1/volumes", json={"name": name, "size_mb": size_mb})

    @classmethod
    async def list_volumes(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> List[Dict[str, Any]]:
        t = cls._transport_for(api_url, api_key, config)
        return (await t.call("GET", "/v1/volumes")).get("volumes", [])

    @classmethod
    async def get_volume(
        cls,
        volume_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}")

    @classmethod
    async def delete_volume(
        cls,
        volume_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("DELETE", f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}")

    @classmethod
    async def upload_volume_file(
        cls,
        volume_id: str,
        path: str,
        data: Union[bytes, str],
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        payload = data.encode("utf-8") if isinstance(data, str) else data
        q = urllib.parse.urlencode({"path": path})
        raw = (
            await t.request(
                "PUT",
                f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}/files?{q}",
                data=payload,
                timeout=60,
                headers={"Content-Type": "application/octet-stream"},
            )
        ).content
        return json.loads(raw.decode()) if raw else {}

    @classmethod
    async def download_volume_file(
        cls,
        volume_id: str,
        path: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> bytes:
        t = cls._transport_for(api_url, api_key, config)
        q = urllib.parse.urlencode({"path": path})
        return (
            await t.request(
                "GET",
                f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}/files?{q}",
                timeout=60,
            )
        ).content

    @classmethod
    async def delete_volume_file(
        cls,
        volume_id: str,
        path: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        q = urllib.parse.urlencode({"path": path})
        return await t.call("DELETE", f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}/files?{q}")

    @classmethod
    async def export_volume(
        cls,
        volume_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> bytes:
        t = cls._transport_for(api_url, api_key, config)
        return (
            await t.request(
                "GET",
                f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}/export",
                timeout=120,
            )
        ).content

    @classmethod
    async def import_volume(
        cls,
        volume_id: str,
        archive_bytes: bytes,
        *,
        replace: bool = False,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        q = urllib.parse.urlencode({"replace": "true" if replace else "false"})
        raw = (
            await t.request(
                "POST",
                f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}/import?{q}",
                data=archive_bytes,
                timeout=120,
                headers={"Content-Type": "application/gzip"},
            )
        ).content
        return json.loads(raw.decode()) if raw else {}

    @classmethod
    async def backup_volume(
        cls,
        volume_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("POST", f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}/backup")

    @classmethod
    async def list_volume_backups(
        cls,
        volume_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}/backups")

    @classmethod
    async def restore_volume(
        cls,
        volume_id: str,
        snapshot_key: str = "",
        *,
        replace: bool = True,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            f"/v1/volumes/{urllib.parse.quote(volume_id, safe='')}/restore",
            json={"snapshot_key": snapshot_key, "replace": replace},
        )

    @classmethod
    async def whoami(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/whoami")

    @classmethod
    async def query_audit(
        cls,
        *,
        sandbox_id: Optional[str] = None,
        kind: Optional[str] = None,
        host: Optional[str] = None,
        limit: int = 100,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        params: Dict[str, str] = {"limit": str(limit)}
        if sandbox_id:
            params["sandbox_id"] = sandbox_id
        if kind:
            params["kind"] = kind
        if host:
            params["host"] = host
        q = urllib.parse.urlencode(params)
        return await t.call("GET", f"/v1/audit/query?{q}")

    async def configure_mcp(
        self,
        servers: Optional[List[Dict[str, Any]]] = None,
        *,
        include_builtins: bool = True,
        rotate_token: bool = False,
    ) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/mcp/servers",
            json={
                "servers": servers or [],
                "include_builtins": include_builtins,
                "rotate_token": rotate_token,
            },
        )

    async def get_mcp(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/mcp/servers")

    async def create_snapshot(self, name: str = "") -> Dict[str, Any]:
        """Capture a true 1-to-many Firecracker memory + disk snapshot of this sandbox."""
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/snapshots", json={"name": name})

    @classmethod
    async def list_snapshots(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> List[Dict[str, Any]]:
        t = cls._transport_for(api_url, api_key, config)
        return (await t.call("GET", "/v1/snapshots")).get("snapshots", [])

    @classmethod
    async def spawn_from_snapshot(
        cls,
        snapshot_id: str,
        *,
        timeout: int = 300,
        auto_pause: bool = True,
        auto_resume: bool = True,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> "AsyncSandbox":
        return await cls.create(
            template=snapshot_id,
            snapshot_id=snapshot_id,
            timeout=timeout,
            auto_pause=auto_pause,
            auto_resume=auto_resume,
            api_url=api_url,
            api_key=api_key,
            config=config,
        )

    @classmethod
    async def delete_snapshot(
        cls,
        snapshot_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("DELETE", f"/v1/snapshots/{urllib.parse.quote(snapshot_id, safe='')}")

    async def create_tunnel(self, port: int, *, protocol: str = "tcp", expires_in_minutes: int = 60) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/tunnels",
            json={
                "port": port,
                "protocol": protocol,
                "expires_in_minutes": expires_in_minutes,
            },
        )

    async def mount_bucket(self, mount: Any) -> Dict[str, Any]:
        body = mount.to_dict() if hasattr(mount, "to_dict") else mount
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/buckets/mount", json=body)

    async def list_buckets(self) -> List[Dict[str, Any]]:
        return (await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/buckets")).get("mounts", [])

    async def sync_buckets(self) -> Dict[str, Any]:
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/buckets/sync")

    @classmethod
    async def create_proxy(
        cls,
        name: str,
        *,
        upstream_proxy_url: str = "",
        allowed_cidrs: Optional[List[str]] = None,
        wireguard: Optional[Dict[str, Any]] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            "/v1/proxies",
            json={
                "name": name,
                "upstream_proxy_url": upstream_proxy_url,
                "allowed_cidrs": allowed_cidrs or [],
                "wireguard": wireguard,
            },
        )

    @classmethod
    async def list_proxies(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> List[Dict[str, Any]]:
        t = cls._transport_for(api_url, api_key, config)
        return (await t.call("GET", "/v1/proxies")).get("proxies", [])

    @classmethod
    async def delete_proxy(
        cls,
        proxy_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("DELETE", f"/v1/proxies/{urllib.parse.quote(proxy_id, safe='')}")

    @classmethod
    async def list_exit_snapshots(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> List[Dict[str, Any]]:
        t = cls._transport_for(api_url, api_key, config)
        return (await t.call("GET", "/v1/exit-snapshots")).get("exit_snapshots", [])

    @classmethod
    async def delete_exit_snapshot(
        cls,
        snapshot_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("DELETE", f"/v1/exit-snapshots/{urllib.parse.quote(snapshot_id, safe='')}")

    @classmethod
    async def list_approvals(
        cls,
        *,
        status: str = "",
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> List[Dict[str, Any]]:
        t = cls._transport_for(api_url, api_key, config)
        suffix = f"?status={urllib.parse.quote(status, safe='')}" if status else ""
        res = await t.call("GET", f"/v1/approvals{suffix}")
        return res if isinstance(res, list) else list(res.get("approvals") or [])

    @classmethod
    async def decide_approval(
        cls,
        approval_id: str,
        approved: bool,
        *,
        decided_by: str = "operator",
        reason: str = "",
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            f"/v1/approvals/{urllib.parse.quote(approval_id, safe='')}/decide",
            json={"approved": approved, "decided_by": decided_by, "reason": reason},
        )

    @classmethod
    async def from_registry_image(
        cls,
        image_ref: str,
        *,
        username: str = "",
        password: str = "",
        pip: Optional[List[str]] = None,
        apt: Optional[List[str]] = None,
        run: Optional[List[str]] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        body: Dict[str, Any] = {
            "from_registry": image_ref,
            "pip": pip or [],
            "apt": apt or [],
            "run": run or [],
        }
        if username:
            body["registry_auth"] = {"username": username, "password": password}
        return await t.call("POST", "/v1/images/from-registry", json=body, timeout=480)

    @classmethod
    async def list_templates(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> List[Dict[str, Any]]:
        t = cls._transport_for(api_url, api_key, config)
        return (await t.call("GET", "/v1/templates")).get("templates", [])

    @classmethod
    async def regions(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> List[Dict[str, Any]]:
        t = cls._transport_for(api_url, api_key, config)
        return (await t.call("GET", "/v1/regions")).get("regions", [])

    @classmethod
    async def account(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/account")

    @classmethod
    async def account_usage(
        cls,
        *,
        from_ts: Optional[str] = None,
        to_ts: Optional[str] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        qs = urllib.parse.urlencode({k: v for k, v in [("from", from_ts), ("to", to_ts)] if v})
        suffix = f"?{qs}" if qs else ""
        return await t.call("GET", f"/v1/account/usage{suffix}")

    @classmethod
    async def claude_managed_agents_config(
        cls,
        *,
        template: str = "claude-agent",
        allowed_domains: Optional[List[str]] = None,
        exit_snapshot: bool = False,
        concurrency: int = 8,
        timeout: int = 7200,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            "/v1/integrations/claude-managed-agents/worker-config",
            json={
                "template": template,
                "allowed_domains": allowed_domains or [],
                "exit_snapshot": exit_snapshot,
                "concurrency": concurrency,
                "timeout": timeout,
            },
        )

    async def create_ssh_access(self, *, expires_in_minutes: int = 60) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/ssh",
            json={"expires_in_minutes": expires_in_minutes},
        )

    async def list_ssh_tokens(self) -> List[Dict[str, Any]]:
        return (await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/ssh")).get("tokens", [])

    async def revoke_ssh_access(self, token_id: str) -> Dict[str, Any]:
        return await self._t.call("DELETE", f"/v1/sandboxes/{self.sandbox_id}/ssh/{token_id}")

    async def audit_log(self, *, format: str = "json") -> Any:
        """Fetch this sandbox's tamper-evident HMAC-SHA256 hash-chained lifecycle audit log."""
        if format == "ndjson":
            raw = (await self._t.request("GET", f"/v1/sandboxes/{self.sandbox_id}/audit?format=ndjson")).content
            return raw.decode("utf-8")
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/audit")

    def get_host(self, port: int) -> str:
        """Public hostname of a port in this sandbox, e.g. ``"3000-i1a2b3c.tenelis.com"``.

        Example:
            await sandbox.run("python3 -m http.server 3000", background=True)
            print("https://" + sandbox.get_host(3000))
        """
        return f"{int(port)}-{self.sandbox_id}.{self._config.domain}"

    def preview_url(self, port: int, path: str = "/") -> str:
        """``https://`` URL of a port (for public previews; see `private_preview_url()`)."""
        return f"https://{self.get_host(port)}/{path.lstrip('/')}"

    async def private_preview_url(self, port: int, path: str = "/", *, expires_in_minutes: int = 60) -> str:
        """A signed URL that opens a port even when previews are private; expires after ``expires_in_minutes``."""
        tok = await self.create_preview_token(port, expires_in_minutes=expires_in_minutes, enforce_private=False)
        return f"{self.preview_url(port, path)}?tenelis_preview_token={tok['token']}"

    def create_lsp_server(
        self,
        language: str,
        project_path: str = "/workspace",
        *,
        command: Optional[str] = None,
        settings: Optional[Dict[str, Any]] = None,
        request_timeout: float = 60.0,
    ) -> AsyncLspServer:
        """A language server for ``language`` (``python``, ``typescript``, ``javascript``) in ``project_path``.

        Use it as a context manager, or call ``start()``/``stop()``. ``command`` runs any other
        stdio language server instead (``gopls``, ``rust-analyzer``, ...).

        Example:
            async with sandbox.create_lsp_server("python", "/workspace") as lsp:
                print((await lsp.completions("app.py", 4, 10)).labels)
        """
        return AsyncLspServer(self, language, project_path, command=command, settings=settings, request_timeout=request_timeout)

    async def create_preview_token(
        self,
        port: int = 8080,
        *,
        expires_in_minutes: int = 60,
        enforce_private: bool = True,
    ) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/preview-token",
            json={
                "port": port,
                "expires_in_minutes": expires_in_minutes,
                "enforce_private": enforce_private,
            },
        )

    async def set_preview_policy(self, *, private: bool) -> Dict[str, Any]:
        return await self._t.call(
            "PUT",
            f"/v1/sandboxes/{self.sandbox_id}/preview-policy",
            json={"private": private},
        )

    async def set_lifecycle(
        self,
        *,
        auto_archive_minutes: int = 0,
        auto_delete_minutes: int = 0,
        workspace_path: str = "/workspace",
    ) -> Dict[str, Any]:
        return await self._t.call(
            "PUT",
            f"/v1/sandboxes/{self.sandbox_id}/lifecycle",
            json={
                "auto_archive_minutes": auto_archive_minutes,
                "auto_delete_minutes": auto_delete_minutes,
                "workspace_path": workspace_path,
            },
        )

    async def archive(self, *, workspace_path: str = "/workspace", auto_delete_minutes: int = 0) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/archive",
            json={
                "workspace_path": workspace_path,
                "auto_delete_minutes": auto_delete_minutes,
            },
        )

    @classmethod
    async def build_image(
        cls,
        image: Union[Image, Dict[str, Any]],
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        spec = image.to_dict() if isinstance(image, Image) else image
        return await t.call("POST", "/v1/images/build", json=spec, timeout=180)

    @classmethod
    async def list_archives(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> List[Dict[str, Any]]:
        t = cls._transport_for(api_url, api_key, config)
        return (await t.call("GET", "/v1/archives")).get("archives", [])

    @classmethod
    async def restore_archive(
        cls,
        archive_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            f"/v1/archives/{urllib.parse.quote(archive_id, safe='')}/restore",
            timeout=90,
        )

    @classmethod
    async def delete_archive(
        cls,
        archive_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("DELETE", f"/v1/archives/{urllib.parse.quote(archive_id, safe='')}")

    @classmethod
    async def create_webhook(
        cls,
        target_url: str,
        events: Optional[List[str]] = None,
        *,
        description: str = "",
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            "/v1/webhooks",
            json={
                "url": target_url,
                "events": events or ["*"],
                "description": description,
            },
        )

    @classmethod
    async def list_webhooks(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> List[Dict[str, Any]]:
        t = cls._transport_for(api_url, api_key, config)
        return (await t.call("GET", "/v1/webhooks")).get("webhooks", [])

    @classmethod
    async def test_webhook(
        cls,
        webhook_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("POST", f"/v1/webhooks/{urllib.parse.quote(webhook_id, safe='')}/test")

    @classmethod
    async def webhook_deliveries(
        cls,
        webhook_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", f"/v1/webhooks/{urllib.parse.quote(webhook_id, safe='')}/deliveries")

    @classmethod
    async def delete_webhook(
        cls,
        webhook_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("DELETE", f"/v1/webhooks/{urllib.parse.quote(webhook_id, safe='')}")

    async def fork(self, *, workspace_path: str = "/workspace", timeout: int = 300) -> Dict[str, Any]:
        """Fork this sandbox's workspace into a fresh Firecracker VM with rotated envd token (C5)."""
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/fork",
            json={"workspace_path": workspace_path, "timeout": timeout},
            timeout=60,
        )

    async def pause(self, *, sync_volumes: bool = True) -> None:
        """Pause the sandbox: memory and disk are kept, compute billing stops. `connect()` resumes it."""
        if sync_volumes and self._volumes:
            await self.sync_volumes()
        await self._t.request("POST", f"/v1/sandboxes/{self.sandbox_id}/pause", data=b"", timeout=60)

    async def policy(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/policy")

    async def approvals(self, *, status: str = "") -> List[Dict[str, Any]]:
        """List HITL approval requests belonging to this sandbox (matches both sandbox ID and broker policy ID)."""
        ids = {self.sandbox_id}
        try:
            pol_id = (await self.policy()).get("sandbox_id")
            if pol_id:
                ids.add(str(pol_id))
        except Exception:
            pass
        all_aprs = await self.list_approvals(status=status, config=self._config)
        return [a for a in all_aprs if a.get("sandbox_id") in ids]

    async def why_awake(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/awake")

    async def spend(self) -> Dict[str, Any]:
        return await self._t.call("GET", "/v1/billing/spend")

    async def revoke_secrets(self) -> Dict[str, Any]:
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/revoke")

    async def audit_export(self, limit: int = 100) -> Dict[str, Any]:
        q = urllib.parse.urlencode({"sandbox_id": self.sandbox_id, "limit": str(limit)})
        return await self._t.call("GET", f"/v1/audit/export?{q}")

    async def audit_query(
        self,
        *,
        kind: Optional[str] = None,
        host: Optional[str] = None,
        limit: int = 100,
    ) -> Dict[str, Any]:
        return await self.query_audit(
            sandbox_id=self.sandbox_id,
            kind=kind,
            host=host,
            limit=limit,
            config=self._config,
        )

    async def audit_verify(self) -> Dict[str, Any]:
        return await self._t.call("GET", "/v1/audit/verify")

    async def patch(
        self,
        *,
        name: Optional[str] = None,
        metadata: Optional[Dict[str, Optional[str]]] = None,
        env: Optional[Dict[str, Optional[str]]] = None,
        network: Any = None,
        idle_timeout: Optional[int] = None,
        max_lifetime: Optional[int] = None,
        auto_delete_seconds: Optional[int] = None,
        auto_resume: Optional[bool] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {}
        if name is not None:
            body["name"] = name
        if metadata is not None:
            body["metadata"] = metadata
        if env is not None:
            body["env"] = env
        if network is not None:
            body["network"] = network
        if idle_timeout is not None:
            body["idle_timeout"] = idle_timeout
        if max_lifetime is not None:
            body["max_lifetime"] = max_lifetime
        if auto_delete_seconds is not None:
            body["auto_delete_seconds"] = auto_delete_seconds
        if auto_resume is not None:
            body["auto_resume"] = auto_resume
        return await self._t.call("PATCH", f"/v1/sandboxes/{self.sandbox_id}", json=body)

    async def resize(
        self,
        *,
        cpu: Optional[int] = None,
        memory_mb: Optional[int] = None,
        disk_mb: Optional[int] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {}
        if cpu is not None:
            body["cpu"] = cpu
        if memory_mb is not None:
            body["memory_mb"] = memory_mb
        if disk_mb is not None:
            body["disk_mb"] = disk_mb
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/resize", json=body)

    async def update_template(
        self,
        template: str,
        *,
        workspace_path: str = "/workspace",
        run_boot_hooks: bool = True,
    ) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/update",
            json={
                "template": template,
                "workspace_path": workspace_path,
                "run_boot_hooks": run_boot_hooks,
            },
        )

    async def exec_named(
        self,
        command: str,
        name: str,
        *,
        ttl_seconds: int = 300,
        cwd: Optional[str] = None,
        env: Optional[Dict[str, str]] = None,
        timeout: Optional[int] = 60,
    ) -> Dict[str, Any]:
        """Idempotent exec: same as ``exec(command, name=name, ...)``."""
        return await self.exec(
            command,
            cwd=cwd,
            env=env,
            name=name,
            ttl_seconds=ttl_seconds,
            timeout=timeout,
        )

    async def metrics(self, *, hours: int = 24) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/metrics?hours={hours}")

    async def events(self, *, from_date: Optional[str] = None, to_date: Optional[str] = None) -> Dict[str, Any]:
        qs = urllib.parse.urlencode({k: v for k, v in [("from", from_date), ("to", to_date)] if v})
        suffix = f"?{qs}" if qs else ""
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/events{suffix}")

    async def expose_public_port(
        self,
        port: int,
        *,
        slug: Optional[str] = None,
        domain_id: Optional[str] = None,
        auto_wake: bool = True,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {"port": port, "auto_wake": auto_wake}
        if slug:
            body["slug"] = slug
        if domain_id:
            body["domain_id"] = domain_id
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/public-ports", json=body)

    async def list_public_ports(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/public-ports")

    async def delete_public_port(self, port_id: str) -> Dict[str, Any]:
        return await self._t.call("DELETE", f"/v1/sandboxes/{self.sandbox_id}/public-ports/{port_id}")

    async def get_sandbox_budget(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/budget")

    async def set_sandbox_budget(self, monthly_cap_usd: float, *, reset_spent: bool = False) -> Dict[str, Any]:
        return await self._t.call(
            "PATCH",
            f"/v1/sandboxes/{self.sandbox_id}/budget",
            json={"monthly_cap_usd": monthly_cap_usd, "reset_spent": reset_spent},
        )

    async def top_up_sandbox_budget(self, amount_usd: float) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/budget/top-up",
            json={"amount_usd": amount_usd},
        )

    async def connect_integration(
        self,
        toolkit: str,
        *,
        callback_url: Optional[str] = None,
        label: Optional[str] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {"toolkit": toolkit}
        if callback_url:
            body["callback_url"] = callback_url
        if label:
            body["label"] = label
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/integrations/connect", json=body)

    async def list_integrations(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/integrations")

    async def create_backup(self, *, slot: str = "on_demand", workspace_path: str = "/workspace") -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/backups",
            json={"slot": slot, "workspace_path": workspace_path},
        )

    async def list_backups(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/backups")

    async def restore_backup(self, backup_id: str, *, run_boot_hooks: bool = True) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/restore",
            json={"backup_id": backup_id, "run_boot_hooks": run_boot_hooks},
        )

    async def android_status(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/android/status")

    async def android_wait(self, timeout_seconds: int = 90) -> Dict[str, Any]:
        st = await self.android_status()
        if st.get("status") in ("disabled", "unavailable", "error"):
            raise TenelisError(
                st.get("last_error") or f"android instance status is {st.get('status')}",
                status=503,
                reason=f"android_{st.get('status')}",
                body=st,
            )
        deadline = time.time() + max(timeout_seconds, 1)
        last_err: Optional[Exception] = None
        while True:
            remaining = int(deadline - time.time())
            if remaining <= 0:
                if last_err is not None:
                    raise last_err
                raise TenelisError(
                    "timed out waiting for Android boot",
                    status=503,
                    reason="node_timeout",
                )
            slice_sec = min(remaining, 25)
            try:
                return await self._t.call(
                    "POST",
                    f"/v1/sandboxes/{self.sandbox_id}/android/wait",
                    json={"timeout_seconds": slice_sec},
                    timeout=slice_sec + 25,
                )
            except TenelisError as err:
                if err.reason == "node_timeout" and time.time() < deadline - 1:  # boot not finished yet
                    last_err = err
                    continue
                raise

    async def android_screenshot(self, fmt: str = "webp") -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/android/screenshot?format={fmt}")

    async def android_tap(self, x: int, y: int) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/android/tap",
            json={"x": x, "y": y},
        )

    async def android_type(self, text: str) -> Dict[str, Any]:
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/android/type", json={"text": text})

    async def android_key(self, key: str) -> Dict[str, Any]:
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/android/key", json={"key": key})

    async def android_adb(self, command: str) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/android/adb",
            json={"command": command},
        )

    async def agent_respond(
        self,
        message: str,
        *,
        session_id: Optional[str] = None,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {"input": message}
        if session_id:
            body["session_id"] = session_id
        if model:
            body["model"] = model
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/agent/responses", json=body)

    async def agent_sessions(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/agent/sessions")

    async def steer_session(
        self,
        session_id: str,
        message: str,
        *,
        author: str = "",
        mode: str = "steer",
        run_immediately: bool = False,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "message": message,
            "mode": mode,
            "run_immediately": run_immediately,
        }
        if author:
            body["author"] = author
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/agent/sessions/{urllib.parse.quote(session_id, safe='')}/steer",
            json=body,
        )

    async def session_participants(self, session_id: str) -> Dict[str, Any]:
        return await self._t.call(
            "GET",
            f"/v1/sandboxes/{self.sandbox_id}/agent/sessions/{urllib.parse.quote(session_id, safe='')}/participants",
        )

    async def set_scale_to_zero(
        self,
        *,
        enabled: bool = True,
        cooldown_seconds: int = 300,
        notify_ms: int = 0,
        notify_command: str = "",
        wake_timeout_seconds: int = 15,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "enabled": enabled,
            "cooldown_seconds": cooldown_seconds,
            "notify_ms": notify_ms,
            "wake_timeout_seconds": wake_timeout_seconds,
        }
        if notify_command:
            body["notify_command"] = notify_command
        return await self._t.call("PUT", f"/v1/sandboxes/{self.sandbox_id}/scale-to-zero", json=body)

    async def get_scale_to_zero(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/scale-to-zero")

    async def standby(self) -> Dict[str, Any]:
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/standby")

    async def checkpoint(
        self,
        label: str = "",
        *,
        description: str = "",
        workspace_path: str = "/workspace",
    ) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/checkpoints",
            json={
                "label": label,
                "description": description,
                "workspace_path": workspace_path,
            },
        )

    async def checkpoints(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/checkpoints")

    async def rollback(self, checkpoint_id: str, *, clean: bool = True) -> Dict[str, Any]:
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/checkpoints/{urllib.parse.quote(checkpoint_id, safe='')}/rollback",
            json={"clean": clean},
        )

    async def branch(
        self,
        *,
        count: int = 1,
        branch_name: str = "",
        branch_names: Optional[List[str]] = None,
        checkpoint_id: str = "",
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {"count": count}
        if branch_name:
            body["branch_name"] = branch_name
        if branch_names:
            body["branch_names"] = branch_names
        if checkpoint_id:
            body["checkpoint_id"] = checkpoint_id
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/branch", json=body)

    async def timeline(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/timeline")

    async def mesh(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/mesh")

    async def set_mesh(
        self,
        *,
        name: Optional[str] = None,
        exposed_ports: Optional[List[int]] = None,
        enabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {}
        if name is not None:
            body["name"] = name
        if exposed_ports is not None:
            body["exposed_ports"] = exposed_ports
        if enabled is not None:
            body["enabled"] = enabled
        return await self._t.call("PATCH", f"/v1/sandboxes/{self.sandbox_id}/mesh", json=body)

    async def sync_mesh_hosts(self) -> Dict[str, Any]:
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/mesh/sync-hosts")

    @classmethod
    async def mesh_peers(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/mesh/peers", timeout=15)

    @classmethod
    async def mesh_dns(
        cls,
        name: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", f"/v1/mesh/dns?name={urllib.parse.quote(name, safe='')}", timeout=15)

    @classmethod
    async def create_domain(
        cls,
        domain: str,
        *,
        validation_method: str = "http",
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            "/v1/domains",
            json={"domain": domain, "validation_method": validation_method},
            timeout=20,
        )

    @classmethod
    async def list_domains(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/domains", timeout=15)

    @classmethod
    async def get_domain(
        cls,
        domain_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", f"/v1/domains/{urllib.parse.quote(domain_id, safe='')}", timeout=15)

    @classmethod
    async def verify_domain(
        cls,
        domain_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            f"/v1/domains/{urllib.parse.quote(domain_id, safe='')}/verify",
            timeout=20,
        )

    @classmethod
    async def delete_domain(
        cls,
        domain_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "DELETE",
            f"/v1/domains/{urllib.parse.quote(domain_id, safe='')}",
            timeout=15,
        )

    async def list_tunnels(self) -> Dict[str, Any]:
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/tunnels", timeout=15)

    async def close_tunnel(self, tunnel_id: str) -> Dict[str, Any]:
        return await self._t.call(
            "DELETE",
            f"/v1/sandboxes/{self.sandbox_id}/tunnels/{urllib.parse.quote(tunnel_id, safe='')}",
            timeout=15,
        )

    def direct_tunnel_url(self, port: int, *, host: str = "127.0.0.1") -> str:
        ws = self.api_url.replace("https://", "wss://", 1).replace("http://", "ws://", 1)
        return f"{ws}/v1/sandboxes/{self.sandbox_id}/tunnels/{int(port)}?host={urllib.parse.quote(host, safe='')}"

    async def set_timeout(self, timeout: int) -> Dict[str, Any]:
        """Extend the sandbox idle/lease timeout in seconds."""
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/timeout",
            json={"timeout": int(timeout)},
            timeout=15,
        )

    async def resume(self, *, timeout: int = 300) -> Dict[str, Any]:
        """Explicitly resume a paused sandbox."""
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/resume",
            json={"timeout": int(timeout)},
            timeout=30,
        )

    async def refresh(self, *, duration: Optional[int] = None) -> Dict[str, Any]:
        """Refresh sandbox lease duration without modifying other fields."""
        body: Dict[str, Any] = {}
        if duration is not None:
            body["duration"] = int(duration)
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/refreshes", json=body, timeout=15)

    async def patch_scale_to_zero(
        self,
        *,
        enabled: Optional[bool] = None,
        cooldown_seconds: Optional[int] = None,
        notify_ms: Optional[int] = None,
        notify_command: Optional[str] = None,
        wake_timeout_seconds: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Partially update scale-to-zero policy fields."""
        body: Dict[str, Any] = {}
        if enabled is not None:
            body["enabled"] = enabled
        if cooldown_seconds is not None:
            body["cooldown_seconds"] = cooldown_seconds
        if notify_ms is not None:
            body["notify_ms"] = notify_ms
        if notify_command is not None:
            body["notify_command"] = notify_command
        if wake_timeout_seconds is not None:
            body["wake_timeout_seconds"] = wake_timeout_seconds
        return await self._t.call("PATCH", f"/v1/sandboxes/{self.sandbox_id}/scale-to-zero", json=body)

    async def spending(self) -> Dict[str, Any]:
        """Get real-time per-sandbox spending breakdown."""
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/spending")

    async def traces(self) -> Dict[str, Any]:
        """Get OpenTelemetry execution traces recorded for this sandbox."""
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/traces")

    def terminal_ws_url(self, *, cols: int = 120, rows: int = 36) -> str:
        """Return the WebSocket URL for the interactive bash PTY terminal."""
        ws = self.api_url.replace("https://", "wss://", 1).replace("http://", "ws://", 1)
        q = urllib.parse.urlencode({"cols": str(cols), "rows": str(rows)})
        return f"{ws}/v1/sandboxes/{self.sandbox_id}/terminal?{q}"

    def exec_ws_url(self, command: str, *, cwd: str = "") -> str:
        """Return the WebSocket URL for bidirectional streaming command execution."""
        ws = self.api_url.replace("https://", "wss://", 1).replace("http://", "ws://", 1)
        params: Dict[str, str] = {"command": command}
        if cwd:
            params["cwd"] = cwd
        q = urllib.parse.urlencode(params)
        return f"{ws}/v1/sandboxes/{self.sandbox_id}/exec/ws?{q}"

    async def mcp_rpc(
        self,
        method: str,
        params: Optional[Dict[str, Any]] = None,
        *,
        request_id: Any = 1,
        mcp_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send a JSON-RPC 2.0 MCP request directly to this sandbox's in-sandbox MCP server."""
        extra = {"Authorization": f"Bearer {mcp_token}"} if mcp_token else None
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/mcp",
            json={
                "jsonrpc": "2.0",
                "id": request_id,
                "method": method,
                "params": params or {},
            },
            headers=extra,
            timeout=60,
        )

    async def delete_backup(self, backup_id: str) -> Dict[str, Any]:
        """Delete a stored workspace backup belonging to this sandbox."""
        return await self._t.call(
            "DELETE",
            f"/v1/sandboxes/{self.sandbox_id}/backups/{urllib.parse.quote(backup_id, safe='')}",
        )

    async def integrations_catalog(self, *, query: str = "", category: str = "") -> Dict[str, Any]:
        """Browse the managed integrations catalog for this sandbox."""
        params = {k: v for k, v in [("q", query), ("category", category)] if v}
        suffix = f"?{urllib.parse.urlencode(params)}" if params else ""
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/integrations/catalog{suffix}")

    async def delete_integration(self, connection_id: str) -> Dict[str, Any]:
        """Disconnect and remove a sandbox integration connection."""
        return await self._t.call(
            "DELETE",
            f"/v1/sandboxes/{self.sandbox_id}/integrations/{urllib.parse.quote(connection_id, safe='')}",
        )

    async def android_swipe(self, x: int, y: int, x2: int, y2: int, *, duration_ms: int = 300) -> Dict[str, Any]:
        """Perform a swipe gesture on the Android 14 instance."""
        return await self._t.call(
            "POST",
            f"/v1/sandboxes/{self.sandbox_id}/android/swipe",
            json={
                "x": int(x),
                "y": int(y),
                "x2": int(x2),
                "y2": int(y2),
                "duration_ms": int(duration_ms),
            },
        )

    async def android_screen(self) -> str:
        """Fetch the live interactive HTML5 Android 14 screen viewer page."""
        return (await self._t.request("GET", f"/v1/sandboxes/{self.sandbox_id}/android/screen")).content.decode("utf-8", errors="replace")

    def android_screen_url(self) -> str:
        """Return the HTTP URL for the interactive Android 14 screen viewer."""
        return f"{self.api_url}/v1/sandboxes/{self.sandbox_id}/android/screen"

    async def agent_health(self) -> Dict[str, Any]:
        """Check health of the in-sandbox agent harness."""
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/agent/health")

    async def agent_models(self) -> Dict[str, Any]:
        """List models available to the in-sandbox agent harness."""
        return await self._t.call("GET", f"/v1/sandboxes/{self.sandbox_id}/agent/models")

    async def create_agent_session(self, *, title: str = "", model: str = "", channel: str = "") -> Dict[str, Any]:
        """Create a new persistent agent harness session inside this sandbox."""
        body: Dict[str, Any] = {}
        if title:
            body["title"] = title
        if model:
            body["model"] = model
        if channel:
            body["channel"] = channel
        return await self._t.call("POST", f"/v1/sandboxes/{self.sandbox_id}/agent/sessions", json=body)

    async def get_agent_session(self, session_id: str) -> Dict[str, Any]:
        """Get metadata and messages for an agent harness session."""
        return await self._t.call(
            "GET",
            f"/v1/sandboxes/{self.sandbox_id}/agent/sessions/{urllib.parse.quote(session_id, safe='')}",
        )

    async def patch_agent_session(
        self,
        session_id: str,
        *,
        title: Optional[str] = None,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update title or model on an agent harness session."""
        body: Dict[str, Any] = {}
        if title is not None:
            body["title"] = title
        if model is not None:
            body["model"] = model
        return await self._t.call(
            "PATCH",
            f"/v1/sandboxes/{self.sandbox_id}/agent/sessions/{urllib.parse.quote(session_id, safe='')}",
            json=body,
        )

    async def delete_agent_session(self, session_id: str) -> Dict[str, Any]:
        """Delete an agent harness session."""
        return await self._t.call(
            "DELETE",
            f"/v1/sandboxes/{self.sandbox_id}/agent/sessions/{urllib.parse.quote(session_id, safe='')}",
        )

    async def list_session_steering(self, session_id: str) -> Dict[str, Any]:
        """List queued multiplayer steering messages for an agent session."""
        return await self._t.call(
            "GET",
            f"/v1/sandboxes/{self.sandbox_id}/agent/sessions/{urllib.parse.quote(session_id, safe='')}/steer",
        )

    @classmethod
    async def list_secrets(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """List organization secrets stored in OpenBao (metadata only; values are never returned)."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/secrets", timeout=15)

    @classmethod
    async def create_secret(
        cls,
        name: str,
        value: str,
        *,
        description: str = "",
        allowed_hosts: Optional[List[str]] = None,
        header_name: str = "",
        header_prefix: str = "",
        require_hitl_approval: bool = False,
        auto_attach: bool = False,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Create an organization secret with optional host allowlist and HITL approval policy."""
        t = cls._transport_for(api_url, api_key, config)
        body: Dict[str, Any] = {
            "name": name,
            "value": value,
            "description": description,
            "require_hitl_approval": require_hitl_approval,
            "auto_attach": auto_attach,
        }
        if allowed_hosts is not None:
            body["allowed_hosts"] = allowed_hosts
        if header_name:
            body["header_name"] = header_name
        if header_prefix:
            body["header_prefix"] = header_prefix
        return await t.call("POST", "/v1/secrets", json=body, timeout=15)

    @classmethod
    async def update_secret(
        cls,
        name: str,
        *,
        value: Optional[str] = None,
        description: Optional[str] = None,
        allowed_hosts: Optional[List[str]] = None,
        header_name: Optional[str] = None,
        header_prefix: Optional[str] = None,
        require_hitl_approval: Optional[bool] = None,
        auto_attach: Optional[bool] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Update an existing organization secret."""
        t = cls._transport_for(api_url, api_key, config)
        body: Dict[str, Any] = {}
        if value is not None:
            body["value"] = value
        if description is not None:
            body["description"] = description
        if allowed_hosts is not None:
            body["allowed_hosts"] = allowed_hosts
        if header_name is not None:
            body["header_name"] = header_name
        if header_prefix is not None:
            body["header_prefix"] = header_prefix
        if require_hitl_approval is not None:
            body["require_hitl_approval"] = require_hitl_approval
        if auto_attach is not None:
            body["auto_attach"] = auto_attach
        return await t.call(
            "PUT",
            f"/v1/secrets/{urllib.parse.quote(name, safe='')}",
            json=body,
            timeout=15,
        )

    @classmethod
    async def delete_secret(
        cls,
        name: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Delete an organization secret."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("DELETE", f"/v1/secrets/{urllib.parse.quote(name, safe='')}", timeout=15)

    @classmethod
    async def list_registries(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """List configured private container registries."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/registries", timeout=15)

    @classmethod
    async def create_registry(
        cls,
        name: str,
        *,
        provider: str = "",
        registry_url: str = "",
        project: str = "",
        username: str = "",
        password: str = "",
        token: str = "",
        service_account_json: str = "",
        role_arn: str = "",
        is_default: bool = False,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Register a private OCI container registry (GHCR, ECR, GAR, Docker Hub, etc.)."""
        t = cls._transport_for(api_url, api_key, config)
        body: Dict[str, Any] = {
            "name": name,
            "provider": provider,
            "url": registry_url,
            "project": project,
            "username": username,
            "password": password,
            "token": token,
            "service_account_json": service_account_json,
            "role_arn": role_arn,
            "is_default": is_default,
        }
        return await t.call("POST", "/v1/registries", json=body, timeout=20)

    @classmethod
    async def delete_registry(
        cls,
        registry_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Delete a configured container registry."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "DELETE",
            f"/v1/registries/{urllib.parse.quote(registry_id, safe='')}",
            timeout=15,
        )

    @classmethod
    async def list_images(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """List cached declarative and registry images."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/images", timeout=15)

    @classmethod
    async def get_image(
        cls,
        image_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Get image metadata and build log by ID."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", f"/v1/images/{urllib.parse.quote(image_id, safe='')}", timeout=15)

    @classmethod
    async def list_certificates(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """List uploaded TLS certificates."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/certificates", timeout=15)

    @classmethod
    async def create_certificate(
        cls,
        name: str,
        common_name: str,
        cert_pem: str,
        key_pem: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Upload a custom TLS certificate."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            "/v1/certificates",
            json={
                "name": name,
                "common_name": common_name,
                "cert_pem": cert_pem,
                "key_pem": key_pem,
            },
            timeout=20,
        )

    @classmethod
    async def delete_certificate(
        cls,
        cert_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Delete a TLS certificate."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "DELETE",
            f"/v1/certificates/{urllib.parse.quote(cert_id, safe='')}",
            timeout=15,
        )

    @classmethod
    async def list_services(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """List all exposed public port services across sandboxes in the project."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/services", timeout=15)

    @classmethod
    async def billing_invoice(
        cls,
        *,
        vat: Optional[float] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Generate an EU EUR SEPA invoice preview."""
        t = cls._transport_for(api_url, api_key, config)
        suffix = f"?{urllib.parse.urlencode({'vat': str(vat)})}" if vat is not None else ""
        return await t.call("GET", f"/v1/billing/invoice{suffix}", timeout=15)

    @classmethod
    async def billing_per_sandbox(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Get per-sandbox metered billing breakdown."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/billing/per-sandbox", timeout=15)

    @classmethod
    async def get_otel_settings(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Get OpenTelemetry OTLP export settings for the organization."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", "/v1/settings/otel", timeout=15)

    @classmethod
    async def put_otel_settings(
        cls,
        *,
        enabled: bool = True,
        endpoint: str = "",
        protocol: str = "http/protobuf",
        headers: Optional[Dict[str, str]] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Configure OpenTelemetry OTLP export settings."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "PUT",
            "/v1/settings/otel",
            json={
                "enabled": enabled,
                "endpoint": endpoint,
                "protocol": protocol,
                "headers": headers or {},
            },
            timeout=15,
        )

    @classmethod
    async def test_otel_settings(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Send a test span to verify OpenTelemetry OTLP connectivity."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("POST", "/v1/settings/otel/test", json={}, timeout=20)

    @classmethod
    async def get_checkpoint(
        cls,
        checkpoint_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Fetch metadata for a specific checkpoint."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "GET",
            f"/v1/checkpoints/{urllib.parse.quote(checkpoint_id, safe='')}",
            timeout=15,
        )

    @classmethod
    async def delete_checkpoint(
        cls,
        checkpoint_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Delete a checkpoint by ID."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "DELETE",
            f"/v1/checkpoints/{urllib.parse.quote(checkpoint_id, safe='')}",
            timeout=15,
        )

    @classmethod
    async def get_proxy(
        cls,
        proxy_id: str,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Fetch metadata for a configured workspace proxy."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call("GET", f"/v1/proxies/{urllib.parse.quote(proxy_id, safe='')}", timeout=15)

    @classmethod
    async def brave_search(
        cls,
        query: str,
        *,
        count: int = 10,
        method: str = "POST",
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Query the managed Brave Search proxy."""
        t = cls._transport_for(api_url, api_key, config)
        if method.upper() == "GET":
            q = urllib.parse.urlencode({"q": query, "count": str(count)})
            return await t.call("GET", f"/v1/search/brave?{q}", timeout=20)
        return await t.call(
            "POST",
            "/v1/search/brave",
            json={"q": query, "count": int(count)},
            timeout=20,
        )

    @classmethod
    async def exa_search(
        cls,
        query: str,
        *,
        num_results: int = 5,
        search_type: str = "",
        contents: Optional[Dict[str, Any]] = None,
        method: str = "POST",
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Query the managed Exa neural search proxy."""
        t = cls._transport_for(api_url, api_key, config)
        if method.upper() == "GET":
            q = urllib.parse.urlencode({"q": query})
            return await t.call("GET", f"/v1/search/exa?{q}", timeout=25)
        body: Dict[str, Any] = {"query": query, "numResults": int(num_results)}
        if search_type:
            body["type"] = search_type
        if contents is not None:
            body["contents"] = contents
        return await t.call("POST", "/v1/search/exa", json=body, timeout=25)

    @classmethod
    async def composio_mcp(
        cls,
        method: str,
        params: Optional[Dict[str, Any]] = None,
        *,
        request_id: Any = 1,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Send a JSON-RPC 2.0 MCP call to the managed Composio proxy."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            "/v1/mcp/composio",
            json={
                "jsonrpc": "2.0",
                "id": request_id,
                "method": method,
                "params": params or {},
            },
            timeout=60,
        )

    @classmethod
    async def tools_mcp(
        cls,
        method: str,
        params: Optional[Dict[str, Any]] = None,
        *,
        request_id: Any = 1,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Send a JSON-RPC 2.0 MCP call to the managed Tools proxy."""
        t = cls._transport_for(api_url, api_key, config)
        return await t.call(
            "POST",
            "/v1/mcp/tools",
            json={
                "jsonrpc": "2.0",
                "id": request_id,
                "method": method,
                "params": params or {},
            },
            timeout=60,
        )

    @classmethod
    async def mesh_connect(
        cls,
        peer: str,
        port: int,
        *,
        payload_text: str = "",
        payload_base64: str = "",
        read_bytes: int = 4096,
        timeout_ms: int = 3000,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """Perform a tenant-isolated TCP probe/payload exchange against a private mesh peer."""
        t = cls._transport_for(api_url, api_key, config)
        body: Dict[str, Any] = {
            "read_bytes": int(read_bytes),
            "timeout_ms": int(timeout_ms),
        }
        if payload_text:
            body["payload_text"] = payload_text
        if payload_base64:
            body["payload_base64"] = payload_base64
        return await t.call(
            "POST",
            f"/v1/mesh/connect/{urllib.parse.quote(peer, safe='')}/{int(port)}",
            json=body,
            timeout=max(15, (int(timeout_ms) // 1000) + 10),
        )

    @classmethod
    async def mesh_proxy(
        cls,
        peer: str,
        port: int,
        subpath: str = "",
        *,
        method: str = "GET",
        body: Any = None,
        headers: Optional[Dict[str, str]] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
        timeout: int = 30,
    ) -> bytes:
        """Proxy an HTTP GET or POST request to a private mesh peer's exposed port."""
        t = cls._transport_for(api_url, api_key, config)
        p_enc = urllib.parse.quote(peer, safe="")
        clean_sub = subpath.lstrip("/")
        data: Optional[bytes] = None
        ct: Optional[str] = None
        if body is not None:
            if isinstance(body, (bytes, bytearray)):
                data = bytes(body)
            elif isinstance(body, str):
                data = body.encode("utf-8")
            else:
                data = json.dumps(body).encode("utf-8")
                ct = "application/json"
        verb = method.upper()
        if clean_sub:
            if verb == "POST":
                return (
                    await t.request(
                        "POST",
                        f"/v1/mesh/proxy/{p_enc}/{int(port)}/{clean_sub}",
                        data=data,
                        headers={**(headers or {}), **({"Content-Type": ct} if ct else {})},
                        timeout=timeout,
                    )
                ).content
            return (
                await t.request(
                    "GET",
                    f"/v1/mesh/proxy/{p_enc}/{int(port)}/{clean_sub}",
                    headers=headers,
                    timeout=timeout,
                )
            ).content
        if verb == "POST":
            return (
                await t.request(
                    "POST",
                    f"/v1/mesh/proxy/{p_enc}/{int(port)}",
                    data=data,
                    headers={**(headers or {}), **({"Content-Type": ct} if ct else {})},
                    timeout=timeout,
                )
            ).content
        return (
            await t.request(
                "GET",
                f"/v1/mesh/proxy/{p_enc}/{int(port)}",
                headers=headers,
                timeout=timeout,
            )
        ).content

    @classmethod
    async def compute_tiers(
        cls,
        *,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> Dict[str, Any]:
        """List available Firecracker vCPU/RAM compute tiers and pricing."""
        t = shared_async_transport(_cfg(config, api_key, api_url))
        return await t.call("GET", "/v1/compute-tiers", timeout=15)
