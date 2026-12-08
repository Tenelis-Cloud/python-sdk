"""Sync-only additions on top of the generated client: serverless apps, interactive terminals."""

from __future__ import annotations

import os
import sys
import threading
from typing import Any, Dict, Optional

from ._config import ClientConfig
from ._sync.client import Tenelis as _GeneratedTenelis
from ._sync.client import _ResourceBase
from ._sync.pty import PtySession
from .app import Dict as CloudDict
from .app import Queue as CloudQueue
from .app import TenelisApp


class ComputeResource(_ResourceBase):
    """Serverless functions, batches, crons, workflows and task queues (``tenelis.compute``)."""

    @property
    def _kw(self) -> Dict[str, Any]:
        return {"api_url": self._c.api_url, "api_key": self._c.api_key}

    def app(self, name: str) -> TenelisApp:
        return TenelisApp(name, api_url=self._c.api_url, api_key=self._c.api_key)

    def functions(self) -> Dict[str, Any]:
        return TenelisApp.list_functions(**self._kw)

    def get_function(self, function_id: str) -> Dict[str, Any]:
        return TenelisApp.get_function(function_id, **self._kw)

    def delete_function(self, function_id: str) -> Dict[str, Any]:
        return TenelisApp.delete_function(function_id, **self._kw)

    def batches(self) -> Dict[str, Any]:
        return TenelisApp.list_batches(**self._kw)

    def get_batch(self, batch_id: str) -> Dict[str, Any]:
        return TenelisApp.get_batch(batch_id, **self._kw)

    def batch_results(self, batch_id: str) -> Dict[str, Any]:
        return TenelisApp.get_batch_results(batch_id, **self._kw)

    def cancel_batch(self, batch_id: str) -> Dict[str, Any]:
        return TenelisApp.cancel_batch(batch_id, **self._kw)

    def crons(self) -> Dict[str, Any]:
        return TenelisApp.list_crons(**self._kw)

    def update_cron(self, cron_id: str, **kwargs: Any) -> Dict[str, Any]:
        return TenelisApp.update_cron(cron_id, **kwargs, **self._kw)

    def trigger_cron(self, cron_id: str) -> Dict[str, Any]:
        return TenelisApp.trigger_cron(cron_id, **self._kw)

    def cron_runs(self, cron_id: str) -> Dict[str, Any]:
        return TenelisApp.list_cron_runs(cron_id, **self._kw)

    def delete_cron(self, cron_id: str) -> Dict[str, Any]:
        return TenelisApp.delete_cron(cron_id, **self._kw)

    def workflows(self) -> Dict[str, Any]:
        return TenelisApp.list_workflows(**self._kw)

    def get_workflow(self, workflow_id: str) -> Dict[str, Any]:
        return TenelisApp.get_workflow(workflow_id, **self._kw)

    def workflow_runs(self, workflow_id: str) -> Dict[str, Any]:
        return TenelisApp.list_workflow_runs(workflow_id, **self._kw)

    def cancel_workflow_run(self, run_id: str) -> Dict[str, Any]:
        return TenelisApp.cancel_workflow_run(run_id, **self._kw)

    def delete_workflow(self, workflow_id: str) -> Dict[str, Any]:
        return TenelisApp.delete_workflow(workflow_id, **self._kw)

    def task_queues(self) -> Dict[str, Any]:
        return TenelisApp.list_task_queues(**self._kw)

    def get_task_queue(self, queue_id: str) -> Dict[str, Any]:
        return TenelisApp.get_task_queue(queue_id, **self._kw)

    def delete_task_queue(self, queue_id: str) -> Dict[str, Any]:
        return TenelisApp.delete_task_queue(queue_id, **self._kw)

    def queues(self) -> Dict[str, Any]:
        return CloudQueue.list(**self._kw)

    def queue(self, name: str, *, create_if_missing: bool = True) -> CloudQueue:
        return CloudQueue.from_name(name, create_if_missing=create_if_missing, **self._kw)

    def dicts(self) -> Dict[str, Any]:
        return CloudDict.list(**self._kw)

    def dict(self, name: str, *, create_if_missing: bool = True) -> CloudDict:
        return CloudDict.from_name(name, create_if_missing=create_if_missing, **self._kw)


class Tenelis(_GeneratedTenelis):
    """Client object: your config plus resource namespaces and a fluent sandbox builder.

    Example:
        from tenelis import Tenelis

        tenelis = Tenelis()                          # TENELIS_API_KEY from the environment
        with tenelis.sandbox("agent-4g").timeout(600).allow_domains("pypi.org").start() as sbx:
            print(sbx.run("python3 -V").stdout)
        print(tenelis.volumes.list())
    """

    def __init__(self, *, api_key: Optional[str] = None, api_url: Optional[str] = None, config: Optional[ClientConfig] = None) -> None:
        super().__init__(api_key=api_key, api_url=api_url, config=config)
        self.compute = ComputeResource(self)

    def app(self, name: str) -> TenelisApp:
        """A serverless `TenelisApp` (functions, workflows, task queues) using this client's key."""
        return TenelisApp(name, api_url=self.api_url, api_key=self.api_key)


def _interact(self: PtySession, *, escape: str = "\x1d") -> int:
    """Connect your terminal to this PTY until the shell exits; ``Ctrl+]`` detaches. Returns the exit code.

    Example:
        with sandbox.pty.create() as term:
            term.interact()
    """
    if not sys.stdin.isatty():
        raise RuntimeError("interact() needs an interactive terminal (stdin is not a TTY)")
    import shutil
    import termios
    import tty

    cols, rows = shutil.get_terminal_size((self.cols, self.rows))
    self.resize(cols, rows)
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    stop = threading.Event()

    def pump_out() -> None:
        for chunk in self:
            os.write(sys.stdout.fileno(), chunk)
        stop.set()

    reader = threading.Thread(target=pump_out, daemon=True)
    reader.start()
    try:
        tty.setraw(fd)
        while not stop.is_set():
            data = os.read(fd, 1024)
            if not data or data == escape.encode():
                break
            self.send(data)
            size = shutil.get_terminal_size((cols, rows))
            if (size.columns, size.lines) != (cols, rows):
                cols, rows = size.columns, size.lines
                self.resize(cols, rows)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    self.close()
    reader.join(timeout=2)
    return -1 if self.exit_code is None else self.exit_code


PtySession.interact = _interact  # type: ignore[attr-defined]
