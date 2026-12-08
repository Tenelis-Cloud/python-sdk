from __future__ import annotations

import inspect
import textwrap
import time
import urllib.parse
from dataclasses import dataclass
from typing import Any, Callable, Iterable, List, Optional, Tuple
from typing import Dict as DictType

from ._compat import _http_json, _resolve_api


@dataclass
class Cron:
    """5-field cron schedule with IANA timezone (e.g. Cron('0 6 * * *', timezone='Europe/Berlin'))."""

    schedule: str
    timezone: str = "UTC"


@dataclass
class CloudBucketMount:
    """Zero-secret host-mediated cloud bucket mount (S3 / R2 / GCS / Backblaze B2)."""

    bucket: str = ""
    endpoint: str = ""
    region: str = "us-east-1"
    mount_path: str = "/mnt/bucket"
    prefix: str = ""
    read_only: bool = False
    access_key_id: str = ""
    secret_access_key: str = ""
    use_default_bucket: bool = False

    def to_dict(self) -> DictType[str, Any]:
        return {
            "bucket": self.bucket,
            "endpoint": self.endpoint,
            "region": self.region,
            "mount_path": self.mount_path,
            "prefix": self.prefix,
            "read_only": self.read_only,
            "access_key_id": self.access_key_id,
            "secret_access_key": self.secret_access_key,
            "use_default_bucket": self.use_default_bucket,
        }


def _extract_source(fn: Callable) -> str:
    import ast

    src = textwrap.dedent(inspect.getsource(fn))
    lines = src.splitlines()
    try:
        tree = ast.parse(src)
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                # node.lineno points to the `def` / `async def` line (after all decorators, including multi-line ones)
                return "\n".join(lines[node.lineno - 1 :]) + "\n"
    except SyntaxError:
        pass
    # Fallback: drop lines until the first top-level `def ` / `async def `
    for idx, line in enumerate(lines):
        stripped = line.lstrip()
        if stripped.startswith("def ") or stripped.startswith("async def "):
            return "\n".join(lines[idx:]) + "\n"
    return "\n".join(lines) + "\n"


class RemoteFunction:
    """Handle for a deployed Tenelis serverless Python function or FastAPI web endpoint."""

    def __init__(
        self,
        app: "TenelisApp",
        fn: Callable,
        *,
        mode: str = "function",
        slug: Optional[str] = None,
        template: str = "agent-4g",
        pip: Optional[List[str]] = None,
        env: Optional[DictType[str, str]] = None,
        timeout: int = 120,
        idle_scale_to_zero: int = 300,
        public: bool = False,
        schedule: Optional[Cron] = None,
        source_code: Optional[str] = None,
    ) -> None:
        self._app = app
        self._fn = fn
        self.name = f"{app.name}-{fn.__name__}"
        self.entrypoint = fn.__name__
        self.mode = mode
        self.slug = slug or f"{app.name}-{fn.__name__}".lower().replace("_", "-")
        self.template = template
        self.pip = list(pip or [])
        self.env = dict(env or {})
        self.timeout = timeout
        self.idle_scale_to_zero = idle_scale_to_zero
        self.public = public
        self.schedule = schedule
        self._source = source_code or _extract_source(fn)
        self.function_id: Optional[str] = None
        self.endpoint_url: Optional[str] = None
        self.cron_id: Optional[str] = None

    def deploy(self, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url or self._app.api_url, api_key or self._app.api_key)
        res = _http_json(
            "POST",
            f"{url}/v1/functions",
            key,
            body={
                "name": self.name,
                "slug": self.slug,
                "mode": self.mode,
                "code": self._source,
                "entrypoint": self.entrypoint,
                "template": self.template,
                "pip": self.pip,
                "env": self.env,
                "timeout_sec": self.timeout,
                "idle_scale_to_zero_sec": self.idle_scale_to_zero,
                "public": self.public,
            },
            timeout=180,
        )
        self.function_id = res["id"]
        self.endpoint_url = res.get("endpoint_url")
        if self.schedule is not None:
            cron = _http_json(
                "POST",
                f"{url}/v1/crons",
                key,
                body={
                    "name": f"{self.name}-cron",
                    "schedule": self.schedule.schedule,
                    "timezone": self.schedule.timezone,
                    "target_type": "function",
                    "function_id": self.function_id,
                },
            )
            self.cron_id = cron["id"]
        return res

    def _ensure_deployed(self) -> Tuple[str, str]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        if not self.function_id:
            self.deploy(api_url=url, api_key=key)
        return url, key

    def remote(self, *args: Any, **kwargs: Any) -> Any:
        url, key = self._ensure_deployed()
        res = _http_json(
            "POST",
            f"{url}/v1/functions/{self.function_id}/invoke",
            key,
            body={"args": list(args), "kwargs": kwargs},
            timeout=max(self.timeout + 15, 60),
        )
        if res.get("error"):
            raise RuntimeError(res["error"])
        return res.get("result")

    def spawn_map(
        self,
        inputs: Iterable[Any],
        *,
        concurrency: int = 4,
        max_retries: int = 2,
        starmap: bool = False,
        snapshot_id: str = "",
    ) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        return _http_json(
            "POST",
            f"{url}/v1/batch",
            key,
            body={
                "inputs": list(inputs),
                "function_id": self.function_id,
                "template": self.template,
                "snapshot_id": snapshot_id,
                "concurrency": concurrency,
                "max_retries": max_retries,
                "starmap": starmap,
            },
            timeout=60,
        )

    def map(self, inputs: Iterable[Any], *, concurrency: int = 4, max_retries: int = 2, poll_interval: float = 0.5) -> List[Any]:
        job = self.spawn_map(inputs, concurrency=concurrency, max_retries=max_retries, starmap=False)
        return self._wait_batch(job["id"], poll_interval=poll_interval)

    def starmap(self, arg_tuples: Iterable[Iterable[Any]], *, concurrency: int = 4, max_retries: int = 2, poll_interval: float = 0.5) -> List[Any]:
        job = self.spawn_map([list(t) for t in arg_tuples], concurrency=concurrency, max_retries=max_retries, starmap=True)
        return self._wait_batch(job["id"], poll_interval=poll_interval)

    def _wait_batch(self, batch_id: str, *, poll_interval: float = 0.5) -> List[Any]:
        url, key = self._ensure_deployed()
        while True:
            st = _http_json("GET", f"{url}/v1/batch/{batch_id}", key)
            if st["status"] in ("completed", "partial_failure", "cancelled"):
                return [it.get("result") for it in st.get("items", [])]
            time.sleep(poll_interval)

    def get(self) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        return _http_json("GET", f"{url}/v1/functions/{urllib.parse.quote(str(self.function_id), safe='')}", key)

    def delete(self) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        return _http_json("DELETE", f"{url}/v1/functions/{urllib.parse.quote(str(self.function_id), safe='')}", key)


class TenelisApp:
    """Modal-style application container for serverless Python functions, web endpoints, crons & batch fan-out."""

    def __init__(self, name: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> None:
        self.name = name
        self.api_url = api_url
        self.api_key = api_key
        self.functions: List[RemoteFunction] = []

    def function(
        self,
        *,
        template: str = "agent-4g",
        pip: Optional[List[str]] = None,
        env: Optional[DictType[str, str]] = None,
        timeout: int = 120,
        idle_scale_to_zero: int = 300,
        schedule: Optional[Cron] = None,
        slug: Optional[str] = None,
    ) -> Callable[[Callable], RemoteFunction]:
        def decorator(fn: Callable) -> RemoteFunction:
            rf = RemoteFunction(
                self,
                fn,
                mode="function",
                slug=slug,
                template=template,
                pip=pip,
                env=env,
                timeout=timeout,
                idle_scale_to_zero=idle_scale_to_zero,
                schedule=schedule,
            )
            self.functions.append(rf)
            return rf

        return decorator

    def fastapi_endpoint(
        self,
        *,
        template: str = "agent-4g",
        pip: Optional[List[str]] = None,
        env: Optional[DictType[str, str]] = None,
        timeout: int = 120,
        idle_scale_to_zero: int = 300,
        public: bool = True,
        slug: Optional[str] = None,
    ) -> Callable[[Callable], RemoteFunction]:
        def decorator(fn: Callable) -> RemoteFunction:
            rf = RemoteFunction(
                self,
                fn,
                mode="web_endpoint",
                slug=slug,
                template=template,
                pip=pip,
                env=env,
                timeout=timeout,
                idle_scale_to_zero=idle_scale_to_zero,
                public=public,
            )
            self.functions.append(rf)
            return rf

        return decorator

    def deploy(self) -> List[DictType[str, Any]]:
        out = [fn.deploy() for fn in self.functions]
        for wf in getattr(self, "workflows", []):
            out.append(wf.deploy())
        for tq in getattr(self, "task_queues", []):
            out.append(tq.deploy())
        return out

    def task_queue(
        self,
        *,
        autoscaler: Optional["QueueDepthAutoscaler"] = None,
        template: str = "agent-4g",
        pip: Optional[List[str]] = None,
        env: Optional[DictType[str, str]] = None,
        max_retries: int = 3,
        timeout: int = 300,
        callback_url: str = "",
        callback_secret: str = "",
        slug: Optional[str] = None,
        source_code: Optional[str] = None,
    ) -> Callable[[Callable], "TaskQueue"]:
        if not hasattr(self, "task_queues"):
            self.task_queues: List[TaskQueue] = []

        def decorator(fn: Callable) -> TaskQueue:
            tq = TaskQueue(
                self,
                fn,
                autoscaler=autoscaler,
                slug=slug,
                template=template,
                pip=pip,
                env=env,
                max_retries=max_retries,
                timeout=timeout,
                callback_url=callback_url,
                callback_secret=callback_secret,
                source_code=source_code,
            )
            self.task_queues.append(tq)
            return tq

        return decorator

    def workflow(
        self,
        *,
        template: str = "agent-4g",
        pip: Optional[List[str]] = None,
        env: Optional[DictType[str, str]] = None,
        max_retries: int = 3,
        timeout: int = 300,
        slug: Optional[str] = None,
        source_code: Optional[str] = None,
    ) -> Callable[[Callable], "DurableWorkflow"]:
        if not hasattr(self, "workflows"):
            self.workflows: List[DurableWorkflow] = []

        def decorator(fn: Callable) -> DurableWorkflow:
            wf = DurableWorkflow(
                self,
                fn,
                slug=slug,
                template=template,
                pip=pip,
                env=env,
                max_retries=max_retries,
                timeout=timeout,
                source_code=source_code,
            )
            self.workflows.append(wf)
            return wf

        return decorator

    # --- Functions, Batch, Crons, Workflows & Task Queue Management ---

    @classmethod
    def list_functions(cls, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/functions", key)

    @classmethod
    def get_function(cls, function_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/functions/{urllib.parse.quote(function_id, safe='')}", key)

    @classmethod
    def delete_function(cls, function_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("DELETE", f"{url}/v1/functions/{urllib.parse.quote(function_id, safe='')}", key)

    @classmethod
    def list_batches(cls, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/batch", key)

    @classmethod
    def get_batch(cls, batch_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/batch/{urllib.parse.quote(batch_id, safe='')}", key)

    @classmethod
    def get_batch_results(cls, batch_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/batch/{urllib.parse.quote(batch_id, safe='')}/results", key)

    @classmethod
    def cancel_batch(cls, batch_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("POST", f"{url}/v1/batch/{urllib.parse.quote(batch_id, safe='')}/cancel", key, body={})

    @classmethod
    def list_crons(cls, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/crons", key)

    @classmethod
    def update_cron(
        cls,
        cron_id: str,
        *,
        schedule: Optional[str] = None,
        timezone: Optional[str] = None,
        enabled: Optional[bool] = None,
        api_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        body: DictType[str, Any] = {}
        if schedule is not None:
            body["schedule"] = schedule
        if timezone is not None:
            body["timezone"] = timezone
        if enabled is not None:
            body["enabled"] = enabled
        return _http_json("PUT", f"{url}/v1/crons/{urllib.parse.quote(cron_id, safe='')}", key, body=body)

    @classmethod
    def delete_cron(cls, cron_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("DELETE", f"{url}/v1/crons/{urllib.parse.quote(cron_id, safe='')}", key)

    @classmethod
    def trigger_cron(cls, cron_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("POST", f"{url}/v1/crons/{urllib.parse.quote(cron_id, safe='')}/trigger", key, body={})

    @classmethod
    def list_cron_runs(cls, cron_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/crons/{urllib.parse.quote(cron_id, safe='')}/runs", key)

    @classmethod
    def list_workflows(cls, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/workflows", key)

    @classmethod
    def get_workflow(cls, workflow_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/workflows/{urllib.parse.quote(workflow_id, safe='')}", key)

    @classmethod
    def delete_workflow(cls, workflow_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("DELETE", f"{url}/v1/workflows/{urllib.parse.quote(workflow_id, safe='')}", key)

    @classmethod
    def list_workflow_runs(cls, workflow_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/workflows/{urllib.parse.quote(workflow_id, safe='')}/runs", key)

    @classmethod
    def cancel_workflow_run(cls, run_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("POST", f"{url}/v1/workflow-runs/{urllib.parse.quote(run_id, safe='')}/cancel", key, body={})

    @classmethod
    def list_task_queues(cls, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/task-queues", key)

    @classmethod
    def get_task_queue(cls, queue_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/task-queues/{urllib.parse.quote(queue_id, safe='')}", key)

    @classmethod
    def delete_task_queue(cls, queue_id: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("DELETE", f"{url}/v1/task-queues/{urllib.parse.quote(queue_id, safe='')}", key)


def step(fn: Optional[Callable] = None, *, name: Optional[str] = None, retries: int = 0, retry_delay: float = 0.2, step_id: Optional[str] = None):
    """Decorator marking a durable checkpointed step inside a Tenelis workflow (no-op locally; checkpointed remotely)."""
    def decorator(target: Callable) -> Callable:
        return target
    return decorator(fn) if fn is not None else decorator


def durable_sleep(seconds: float) -> None:
    """Durable workflow timer (suspends compute at $0 remotely; sleeps locally)."""
    time.sleep(seconds)


def durable_sleep_until(iso_timestamp: str) -> None:
    """Durable workflow timer until an ISO-8601 UTC timestamp."""
    _ = iso_timestamp


def wait_for_event(event_name: str) -> Any:
    """Durable workflow external signal wait (suspends compute at $0 until POST /v1/workflow-runs/{id}/events/{name})."""
    raise RuntimeError(f"wait_for_event({event_name!r}) requires execution inside a Tenelis DurableWorkflow")


class DurableWorkflow:
    """Handle for a deployed Tenelis durable step-checkpointed Python workflow."""

    def __init__(
        self,
        app: TenelisApp,
        fn: Callable,
        *,
        slug: Optional[str] = None,
        template: str = "agent-4g",
        pip: Optional[List[str]] = None,
        env: Optional[DictType[str, str]] = None,
        max_retries: int = 3,
        timeout: int = 300,
        source_code: Optional[str] = None,
    ) -> None:
        self._app = app
        self._fn = fn
        self.name = f"{app.name}-{fn.__name__}"
        self.entrypoint = fn.__name__
        self.slug = slug or f"{app.name}-{fn.__name__}".lower().replace("_", "-")
        self.template = template
        self.pip = list(pip or [])
        self.env = dict(env or {})
        self.max_retries = max_retries
        self.timeout = timeout
        self._source = source_code or _extract_source(fn)
        self.workflow_id: Optional[str] = None

    def deploy(self, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url or self._app.api_url, api_key or self._app.api_key)
        res = _http_json(
            "POST",
            f"{url}/v1/workflows",
            key,
            body={
                "name": self.name,
                "slug": self.slug,
                "code": self._source,
                "entrypoint": self.entrypoint,
                "template": self.template,
                "pip": self.pip,
                "env": self.env,
                "max_retries": self.max_retries,
                "timeout_sec": self.timeout,
            },
            timeout=180,
        )
        self.workflow_id = res["id"]
        return res

    def _ensure_deployed(self) -> Tuple[str, str]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        if not self.workflow_id:
            self.deploy(api_url=url, api_key=key)
        return url, key

    def start(
        self,
        *args: Any,
        idempotency_key: str = "",
        wait: bool = False,
        wait_timeout_sec: int = 60,
        **kwargs: Any,
    ) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        body: DictType[str, Any] = {
            "args": list(args),
            "kwargs": kwargs,
            "wait": wait,
            "wait_timeout_sec": wait_timeout_sec,
        }
        if idempotency_key:
            body["idempotency_key"] = idempotency_key
        return _http_json("POST", f"{url}/v1/workflows/{self.workflow_id}/runs", key, body=body, timeout=max(wait_timeout_sec + 15, 60))

    def run(self, *args: Any, idempotency_key: str = "", wait_timeout_sec: int = 60, **kwargs: Any) -> DictType[str, Any]:
        return self.start(*args, idempotency_key=idempotency_key, wait=True, wait_timeout_sec=wait_timeout_sec, **kwargs)

    def get_run(self, run_id: str) -> DictType[str, Any]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        return _http_json("GET", f"{url}/v1/workflow-runs/{urllib.parse.quote(run_id, safe='')}", key)

    def resume(self, run_id: str) -> DictType[str, Any]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        return _http_json("POST", f"{url}/v1/workflow-runs/{urllib.parse.quote(run_id, safe='')}/resume", key, body={})

    def send_event(self, run_id: str, event_name: str, payload: Any = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        return _http_json(
            "POST",
            f"{url}/v1/workflow-runs/{urllib.parse.quote(run_id, safe='')}/events/{urllib.parse.quote(event_name, safe='')}",
            key,
            body={"payload": payload},
        )

    def get(self) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        return _http_json("GET", f"{url}/v1/workflows/{urllib.parse.quote(str(self.workflow_id), safe='')}", key)

    def delete(self) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        return _http_json("DELETE", f"{url}/v1/workflows/{urllib.parse.quote(str(self.workflow_id), safe='')}", key)

    def list_runs(self) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        return _http_json("GET", f"{url}/v1/workflows/{urllib.parse.quote(str(self.workflow_id), safe='')}/runs", key)

    def cancel_run(self, run_id: str) -> DictType[str, Any]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        return _http_json("POST", f"{url}/v1/workflow-runs/{urllib.parse.quote(run_id, safe='')}/cancel", key, body={})


@dataclass
class QueueDepthAutoscaler:
    """Horizontal worker-pool autoscaler driven by queued backlog depth."""

    min_containers: int = 0
    max_containers: int = 5
    tasks_per_container: int = 1
    keep_warm_seconds: int = 300

    def to_dict(self) -> DictType[str, Any]:
        return {
            "min_containers": self.min_containers,
            "max_containers": self.max_containers,
            "tasks_per_container": self.tasks_per_container,
            "keep_warm_seconds": self.keep_warm_seconds,
        }


class TaskQueue:
    """Handle for a managed async Python worker queue with QueueDepthAutoscaler & signed callback_url."""

    def __init__(
        self,
        app: TenelisApp,
        fn: Callable,
        *,
        autoscaler: Optional[QueueDepthAutoscaler] = None,
        slug: Optional[str] = None,
        template: str = "agent-4g",
        pip: Optional[List[str]] = None,
        env: Optional[DictType[str, str]] = None,
        max_retries: int = 3,
        timeout: int = 300,
        callback_url: str = "",
        callback_secret: str = "",
        source_code: Optional[str] = None,
    ) -> None:
        self._app = app
        self._fn = fn
        self.name = f"{app.name}-{fn.__name__}"
        self.entrypoint = fn.__name__
        self.slug = slug or f"{app.name}-{fn.__name__}".lower().replace("_", "-")
        self.autoscaler = autoscaler or QueueDepthAutoscaler()
        self.template = template
        self.pip = list(pip or [])
        self.env = dict(env or {})
        self.max_retries = max_retries
        self.timeout = timeout
        self.callback_url = callback_url
        self.callback_secret = callback_secret
        self._source = source_code or _extract_source(fn)
        self.queue_id: Optional[str] = None

    def deploy(self, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url or self._app.api_url, api_key or self._app.api_key)
        res = _http_json(
            "POST",
            f"{url}/v1/task-queues",
            key,
            body={
                "name": self.name,
                "slug": self.slug,
                "code": self._source,
                "entrypoint": self.entrypoint,
                "template": self.template,
                "pip": self.pip,
                "env": self.env,
                "max_retries": self.max_retries,
                "timeout_sec": self.timeout,
                "callback_url": self.callback_url,
                "callback_secret": self.callback_secret,
                "autoscaler": self.autoscaler.to_dict(),
            },
            timeout=180,
        )
        self.queue_id = res["id"]
        return res

    def _ensure_deployed(self) -> Tuple[str, str]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        if not self.queue_id:
            self.deploy(api_url=url, api_key=key)
        return url, key

    def put(self, payload: Any = None, *, callback_url: str = "", max_retries: int = 0, **kwargs: Any) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        body: DictType[str, Any] = {}
        if kwargs:
            body["kwargs"] = kwargs
        else:
            body["payload"] = payload
        if callback_url:
            body["callback_url"] = callback_url
        if max_retries > 0:
            body["max_retries"] = max_retries
        return _http_json("POST", f"{url}/v1/task-queues/{self.queue_id}/tasks", key, body=body, timeout=30)

    def put_many(self, items: Iterable[Any], *, callback_url: str = "") -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        body: DictType[str, Any] = {"items": list(items)}
        if callback_url:
            body["callback_url"] = callback_url
        return _http_json("POST", f"{url}/v1/task-queues/{self.queue_id}/tasks", key, body=body, timeout=30)

    def get_task(self, task_id: str) -> DictType[str, Any]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        return _http_json("GET", f"{url}/v1/tasks/{urllib.parse.quote(task_id, safe='')}", key)

    def wait(self, task_id: str, *, poll_interval: float = 0.3, timeout: float = 120.0) -> DictType[str, Any]:
        deadline = time.time() + timeout
        while time.time() < deadline:
            t = self.get_task(task_id)
            if t.get("status") in ("completed", "failed", "dead_letter", "cancelled"):
                return t
            time.sleep(poll_interval)
        raise TimeoutError(f"timed out waiting for task {task_id}")

    def update_autoscaler(self, autoscaler: QueueDepthAutoscaler) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        self.autoscaler = autoscaler
        return _http_json("PATCH", f"{url}/v1/task-queues/{self.queue_id}", key, body={"autoscaler": autoscaler.to_dict()})

    def list_tasks(self, *, status: str = "") -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        q = f"?status={urllib.parse.quote(status, safe='')}" if status else ""
        return _http_json("GET", f"{url}/v1/task-queues/{self.queue_id}/tasks{q}", key)

    def cancel_task(self, task_id: str) -> DictType[str, Any]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        return _http_json("POST", f"{url}/v1/tasks/{urllib.parse.quote(task_id, safe='')}/cancel", key, body={})

    def retry_task(self, task_id: str) -> DictType[str, Any]:
        _, url, key = _resolve_api(self._app.api_url, self._app.api_key)
        return _http_json("POST", f"{url}/v1/tasks/{urllib.parse.quote(task_id, safe='')}/retry", key, body={})

    def get(self) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        return _http_json("GET", f"{url}/v1/task-queues/{urllib.parse.quote(str(self.queue_id), safe='')}", key)

    def delete(self) -> DictType[str, Any]:
        url, key = self._ensure_deployed()
        return _http_json("DELETE", f"{url}/v1/task-queues/{urllib.parse.quote(str(self.queue_id), safe='')}", key)


class Queue:
    """Distributed cloud FIFO queue shared across sandboxes, functions, and SDK clients."""

    def __init__(self, name: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> None:
        self.name = name
        _, self._url, self._key = _resolve_api(api_url, api_key)

    @classmethod
    def list(cls, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/queues", key)

    @classmethod
    def from_name(cls, name: str, *, create_if_missing: bool = True, api_url: Optional[str] = None, api_key: Optional[str] = None) -> "Queue":
        q = cls(name, api_url=api_url, api_key=api_key)
        if create_if_missing:
            _http_json("POST", f"{q._url}/v1/queues", q._key, body={"name": name})
        return q

    def put(self, item: Any, *, partition: str = "default") -> DictType[str, Any]:
        return _http_json("POST", f"{self._url}/v1/queues/{urllib.parse.quote(self.name, safe='')}/put", self._key, body={"item": item, "partition": partition})

    def put_many(self, items: List[Any], *, partition: str = "default") -> DictType[str, Any]:
        return _http_json("POST", f"{self._url}/v1/queues/{urllib.parse.quote(self.name, safe='')}/put", self._key, body={"items": items, "partition": partition})

    def get(self, *, timeout_ms: int = 0, partition: str = "default") -> Any:
        res = self.get_many(max_items=1, timeout_ms=timeout_ms, partition=partition)
        return res[0] if res else None

    def get_many(self, *, max_items: int = 10, timeout_ms: int = 0, partition: str = "default") -> List[Any]:
        res = _http_json(
            "POST",
            f"{self._url}/v1/queues/{urllib.parse.quote(self.name, safe='')}/get",
            self._key,
            body={"max_items": max_items, "timeout_ms": timeout_ms, "partition": partition},
            timeout=max(30, (timeout_ms // 1000) + 10),
        )
        return list(res.get("items") or [])

    def len(self, *, partition: str = "default") -> int:
        q = urllib.parse.urlencode({"partition": partition})
        return int(_http_json("GET", f"{self._url}/v1/queues/{urllib.parse.quote(self.name, safe='')}/len?{q}", self._key).get("len", 0))

    def delete(self) -> DictType[str, Any]:
        return _http_json("DELETE", f"{self._url}/v1/queues/{urllib.parse.quote(self.name, safe='')}", self._key)


class Dict:
    """Distributed cloud key-value dictionary shared across sandboxes, functions, and SDK clients."""

    def __init__(self, name: str, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> None:
        self.name = name
        _, self._url, self._key = _resolve_api(api_url, api_key)

    @classmethod
    def list(cls, *, api_url: Optional[str] = None, api_key: Optional[str] = None) -> DictType[str, Any]:
        _, url, key = _resolve_api(api_url, api_key)
        return _http_json("GET", f"{url}/v1/dicts", key)

    @classmethod
    def from_name(cls, name: str, *, create_if_missing: bool = True, api_url: Optional[str] = None, api_key: Optional[str] = None) -> "Dict":
        d = cls(name, api_url=api_url, api_key=api_key)
        if create_if_missing:
            _http_json("POST", f"{d._url}/v1/dicts", d._key, body={"name": name})
        return d

    def put(self, key: str, value: Any, *, ttl_seconds: int = 0) -> DictType[str, Any]:
        return _http_json(
            "PUT",
            f"{self._url}/v1/dicts/{urllib.parse.quote(self.name, safe='')}/items/{urllib.parse.quote(key, safe='')}",
            self._key,
            body={"value": value, "ttl_seconds": ttl_seconds},
        )

    def get(self, key: str, default: Any = None) -> Any:
        try:
            res = _http_json(
                "GET",
                f"{self._url}/v1/dicts/{urllib.parse.quote(self.name, safe='')}/items/{urllib.parse.quote(key, safe='')}",
                self._key,
            )
            return res.get("value")
        except Exception:
            return default

    def __getitem__(self, key: str) -> Any:
        res = _http_json(
            "GET",
            f"{self._url}/v1/dicts/{urllib.parse.quote(self.name, safe='')}/items/{urllib.parse.quote(key, safe='')}",
            self._key,
        )
        return res.get("value")

    def __setitem__(self, key: str, value: Any) -> None:
        self.put(key, value)

    def __delitem__(self, key: str) -> None:
        _http_json(
            "DELETE",
            f"{self._url}/v1/dicts/{urllib.parse.quote(self.name, safe='')}/items/{urllib.parse.quote(key, safe='')}",
            self._key,
        )

    def items(self, *, prefix: str = "") -> DictType[str, Any]:
        q = urllib.parse.urlencode({"prefix": prefix}) if prefix else ""
        suffix = f"?{q}" if q else ""
        return _http_json("GET", f"{self._url}/v1/dicts/{urllib.parse.quote(self.name, safe='')}/items{suffix}", self._key).get("items", {})

    def keys(self, *, prefix: str = "") -> List[str]:
        return list(self.items(prefix=prefix).keys())

    def delete(self) -> DictType[str, Any]:
        return _http_json("DELETE", f"{self._url}/v1/dicts/{urllib.parse.quote(self.name, safe='')}", self._key)
