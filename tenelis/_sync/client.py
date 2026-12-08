# This file is generated from tenelis/_async by scripts/unasync.py. Do not edit.
"""`Tenelis`: a client object with resource namespaces and a fluent sandbox builder.

This file is the source of truth: ``tenelis/_sync/client.py`` (`Tenelis`) is generated from it by
``scripts/unasync.py``.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional, Union
from typing import Dict as DictType

from .._sync_helpers import maybe_await
from .._config import ClientConfig
from .._errors import TenelisError
from .._results import BuildLogEvent
from .._transport_sync import shared_sync_transport
from .._utils import SecretRule, VolumeMount
from ..app import CloudBucketMount
from ..toolbox import Image
from .sandbox import Sandbox, SandboxPaginator, _cfg

_LLM_ENV_VAR_MAP: DictType[str, str] = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "google": "GOOGLE_API_KEY",
    "deepseek": "DEEPSEEK_API_KEY",
    "xai": "XAI_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "exa": "EXA_API_KEY",
    "brave": "BRAVE_SEARCH_API_KEY",
}


class SandboxBuilder:
    """Fluent, chainable builder for launching Tenelis Firecracker sandboxes."""

    def __init__(self, client: "Tenelis", template: Optional[str] = None) -> None:
        self._client = client
        self._template = template
        self._image: Optional[Union[Image, DictType[str, Any]]] = None
        self._image_id: Optional[str] = None
        self._cpu_count: int = 0
        self._memory_mb: int = 0
        self._disk_mb: int = 0
        self._auto_archive_minutes: int = 0
        self._auto_delete_minutes: int = 0
        self._secret_names: List[str] = []
        self._timeout: int = 300
        self._idle_timeout: int = 0
        self._max_lifetime: int = 0
        self._auto_pause: bool = True
        self._auto_resume: bool = True
        self._exit_snapshot: bool = False
        self._private_preview: bool = False
        self._region: Optional[str] = None
        self._managed_services: bool = False
        self._snapshot_id: Optional[str] = None
        self._proxy_id: Optional[str] = None
        self._deny_all: bool = False
        self._allowed_domains: Optional[List[str]] = None
        self._allowed_cidrs: Optional[List[str]] = None
        self._denied_cidrs: Optional[List[str]] = None
        self._allow_private_cidrs: Optional[List[str]] = None
        self._approval_domains: List[str] = []
        self._approval_webhook: str = ""
        self._http_rules: List[DictType[str, Any]] = []
        self._max_request_bytes: int = 0
        self._max_response_bytes: int = 0
        self._secrets: List[Union[SecretRule, DictType[str, Any]]] = []
        self._call_budget: int = 0
        self._inspect_l7: bool = False
        self._volumes: List[VolumeMount] = []
        self._buckets: List[Any] = []
        self._env_vars: DictType[str, str] = {}
        self._metadata: DictType[str, str] = {}
        self._idempotency_key: Optional[str] = None

    def template(self, template: str) -> "SandboxBuilder":
        self._template = template
        return self

    def image(self, image: Union[Image, DictType[str, Any]]) -> "SandboxBuilder":
        """Start from a declarative `Image` (built and cached by the gateway on first use).

        Example:
            img = Image.base("agent-python-4g").pip_install("pandas", "matplotlib")
            sbx = client.sandbox().image(img).start()
        """
        self._image = image
        self._image_id = None
        return self

    def from_image(self, image_id: str) -> "SandboxBuilder":
        """Start from an image built earlier with ``client.images.build(...)``."""
        self._image_id = image_id
        self._image = None
        return self

    def resources(self, *, cpu: int = 0, memory_mb: int = 0, disk_mb: int = 0) -> "SandboxBuilder":
        """Override the template's VM shape (vCPUs, RAM and disk in MB)."""
        self._cpu_count = int(cpu)
        self._memory_mb = int(memory_mb)
        self._disk_mb = int(disk_mb)
        return self

    def auto_archive(self, idle_minutes: int) -> "SandboxBuilder":
        """Archive the workspace to cold storage after this many idle minutes."""
        self._auto_archive_minutes = int(idle_minutes)
        return self

    def auto_delete(self, idle_minutes: int) -> "SandboxBuilder":
        """Delete the sandbox after this many idle minutes."""
        self._auto_delete_minutes = int(idle_minutes)
        return self

    def with_vault_secrets(self, *names: str) -> "SandboxBuilder":
        """Attach organization vault secrets (created with ``client.secrets.create``) by name."""
        for n in names:
            if n and n not in self._secret_names:
                self._secret_names.append(n)
        return self

    def timeout(self, seconds: int) -> "SandboxBuilder":
        self._timeout = int(seconds)
        return self

    def idle_timeout(self, seconds: int) -> "SandboxBuilder":
        self._idle_timeout = int(seconds)
        return self

    def max_lifetime(self, seconds: int) -> "SandboxBuilder":
        self._max_lifetime = int(seconds)
        return self

    def auto_pause(self, enabled: bool = True) -> "SandboxBuilder":
        self._auto_pause = enabled
        return self

    def auto_resume(self, enabled: bool = True) -> "SandboxBuilder":
        self._auto_resume = enabled
        return self

    def exit_snapshot(self, enabled: bool = True) -> "SandboxBuilder":
        self._exit_snapshot = enabled
        return self

    def private_preview(self, enabled: bool = True) -> "SandboxBuilder":
        self._private_preview = enabled
        return self

    def region(self, region: str) -> "SandboxBuilder":
        self._region = region
        return self

    def managed_services(self, enabled: bool = True) -> "SandboxBuilder":
        """Inject zero-secret `TENELIS_MANAGED_TOKEN` for managed Brave/Exa/Composio MCP calls."""
        self._managed_services = enabled
        return self

    def from_snapshot(self, snapshot_id: str) -> "SandboxBuilder":
        self._snapshot_id = snapshot_id
        return self

    def proxy(self, proxy_id: str) -> "SandboxBuilder":
        self._proxy_id = proxy_id
        return self

    def deny_all_egress(self, enabled: bool = True) -> "SandboxBuilder":
        self._deny_all = enabled
        return self

    def allow_domains(self, *domains: str) -> "SandboxBuilder":
        if self._allowed_domains is None:
            self._allowed_domains = []
        for d in domains:
            if d and d not in self._allowed_domains:
                self._allowed_domains.append(d)
        return self

    def allow_cidrs(self, *cidrs: str) -> "SandboxBuilder":
        self._allowed_cidrs = list(self._allowed_cidrs or []) + list(cidrs)
        return self

    def deny_cidrs(self, *cidrs: str) -> "SandboxBuilder":
        self._denied_cidrs = list(self._denied_cidrs or []) + list(cidrs)
        return self

    def allow_private_cidrs(self, *cidrs: str) -> "SandboxBuilder":
        self._allow_private_cidrs = list(self._allow_private_cidrs or []) + list(cidrs)
        return self

    def with_approval_domains(self, *domains: str, webhook_url: str = "") -> "SandboxBuilder":
        """Require Human-in-the-Loop (HITL) approval for egress requests to these domains."""
        for d in domains:
            if d and d not in self._approval_domains:
                self._approval_domains.append(d)
        if webhook_url:
            self._approval_webhook = webhook_url
        return self

    def with_http_rule(self, rule: DictType[str, Any]) -> "SandboxBuilder":
        self._http_rules.append(rule)
        return self

    def payload_limits(self, *, max_request_bytes: int = 0, max_response_bytes: int = 0) -> "SandboxBuilder":
        self._max_request_bytes = max_request_bytes
        self._max_response_bytes = max_response_bytes
        return self

    def with_secret(
        self,
        name: str,
        *,
        domain: str,
        header: str,
        value: str,
        prefix: str = "",
        allow_domain: bool = True,
    ) -> "SandboxBuilder":
        """Attach a zero-secret broker injection rule (real value never enters the microVM)."""
        self._secrets.append(SecretRule(name=name, domain=domain, header=header, value=value, prefix=prefix))
        if allow_domain and domain:
            self.allow_domains(domain)
        return self

    def with_secret_rule(self, rule: SecretRule, *, allow_domain: bool = True) -> "SandboxBuilder":
        self._secrets.append(rule)
        if allow_domain and rule.domain:
            self.allow_domains(rule.domain)
        return self

    def with_llm_provider(
        self,
        provider: str,
        api_key: str,
        *,
        domain: str = "",
        placeholder: str = "tenelis-broker-injected",
    ) -> "SandboxBuilder":
        """Configure zero-secret broker injection for an LLM or search provider (`openai`, `anthropic`,
        `google`, `deepseek`, `xai`, `openrouter`, `exa`, `brave`).

        Automatically allowlists the provider domain, registers the OpenBao broker rule, and
        injects a safe placeholder env var so LangChain / LangGraph / DeepAgents inside the VM
        work with zero real credentials inside the VM.
        """
        rule = SecretRule.for_llm_provider(provider, api_key, domain=domain)
        self.with_secret_rule(rule, allow_domain=True)
        env_name = _LLM_ENV_VAR_MAP.get(provider.strip().lower())
        if env_name and placeholder:
            self._env_vars[env_name] = placeholder
        return self

    def call_budget(self, max_calls: int) -> "SandboxBuilder":
        self._call_budget = int(max_calls)
        return self

    def inspect_l7(self, enabled: bool = True) -> "SandboxBuilder":
        self._inspect_l7 = enabled
        return self

    def mount_volume(self, volume_id: str, mount_path: str = "/workspace", *, read_only: bool = False) -> "SandboxBuilder":
        self._volumes.append(VolumeMount(volume_id=volume_id, mount_path=mount_path, read_only=read_only))
        return self

    def mount_bucket(self, bucket: Union[CloudBucketMount, DictType[str, Any]]) -> "SandboxBuilder":
        self._buckets.append(bucket)
        return self

    def env(self, **variables: str) -> "SandboxBuilder":
        self._env_vars.update({str(k): str(v) for k, v in variables.items()})
        return self

    def metadata(self, **tags: str) -> "SandboxBuilder":
        self._metadata.update({str(k): str(v) for k, v in tags.items()})
        return self

    def idempotency_key(self, key: str) -> "SandboxBuilder":
        self._idempotency_key = key
        return self

    def start(self) -> Sandbox:
        """Launch the sandbox and return it."""
        return Sandbox.create(
            template=self._template,
            image=self._image,
            image_id=self._image_id,
            cpu_count=self._cpu_count,
            memory_mb=self._memory_mb,
            disk_mb=self._disk_mb,
            auto_archive_minutes=self._auto_archive_minutes,
            auto_delete_minutes=self._auto_delete_minutes,
            secret_names=self._secret_names or None,
            timeout=self._timeout,
            idle_timeout=self._idle_timeout,
            max_lifetime=self._max_lifetime,
            auto_pause=self._auto_pause,
            auto_resume=self._auto_resume,
            exit_snapshot=self._exit_snapshot,
            private_preview=self._private_preview,
            region=self._region,
            managed_services=self._managed_services,
            snapshot_id=self._snapshot_id,
            proxy_id=self._proxy_id,
            deny_all=self._deny_all,
            allowed_domains=self._allowed_domains,
            allowed_cidrs=self._allowed_cidrs,
            denied_cidrs=self._denied_cidrs,
            allow_private_cidrs=self._allow_private_cidrs,
            approval_domains=self._approval_domains or None,
            approval_webhook=self._approval_webhook,
            http_rules=self._http_rules or None,
            max_request_bytes=self._max_request_bytes,
            max_response_bytes=self._max_response_bytes,
            secrets=self._secrets or None,
            call_budget=self._call_budget,
            inspect_l7=self._inspect_l7,
            volumes=self._volumes or None,
            bucket_mounts=self._buckets or None,
            env_vars=self._env_vars or None,
            metadata=self._metadata or None,
            idempotency_key=self._idempotency_key,
            config=self._client.config,
        )

    # Alias for users who prefer .create()
    create = start

    def __enter__(self) -> Sandbox:
        self._started = self.start()
        return self._started

    def __exit__(self, *exc: Any) -> None:
        self._started.kill()


# -----------------------------------------------------------------------------
# Resource Namespaces on Tenelis Client
# -----------------------------------------------------------------------------


class _ResourceBase:
    def __init__(self, client: "Tenelis") -> None:
        self._c = client

    @property
    def _kw(self) -> DictType[str, Any]:
        return {"config": self._c.config}


class SandboxesResource(_ResourceBase):
    def builder(self, template: Optional[str] = None) -> SandboxBuilder:
        return SandboxBuilder(self._c, template=template)

    def create(self, template: Optional[str] = None, **kwargs: Any) -> Sandbox:
        kwargs.setdefault("config", self._c.config)
        return Sandbox.create(template=template, **kwargs)

    def connect(self, sandbox_id: str, *, timeout: int = 300) -> Sandbox:
        return Sandbox.connect(sandbox_id, timeout=timeout, **self._kw)

    def list(
        self,
        *,
        limit: int = 50,
        state: Optional[str] = None,
        metadata: Optional[DictType[str, str]] = None,
    ) -> SandboxPaginator:
        return Sandbox.list_paginated(limit=limit, state=state, metadata=metadata, **self._kw)


class VolumesResource(_ResourceBase):
    def create(self, name: str, *, size_mb: int = 1024) -> DictType[str, Any]:
        return Sandbox.create_volume(name, size_mb=size_mb, **self._kw)

    def list(self) -> List[DictType[str, Any]]:
        return Sandbox.list_volumes(**self._kw)

    def get(self, volume_id: str) -> DictType[str, Any]:
        return Sandbox.get_volume(volume_id, **self._kw)

    def delete(self, volume_id: str) -> DictType[str, Any]:
        return Sandbox.delete_volume(volume_id, **self._kw)

    def upload(self, volume_id: str, remote_path: str, data: Union[bytes, str]) -> DictType[str, Any]:
        raw = data.encode("utf-8") if isinstance(data, str) else data
        return Sandbox.upload_volume_file(volume_id, remote_path, raw, **self._kw)

    def download(self, volume_id: str, remote_path: str) -> bytes:
        return Sandbox.download_volume_file(volume_id, remote_path, **self._kw)

    def delete_file(self, volume_id: str, remote_path: str) -> DictType[str, Any]:
        return Sandbox.delete_volume_file(volume_id, remote_path, **self._kw)

    def export(self, volume_id: str) -> bytes:
        return Sandbox.export_volume(volume_id, **self._kw)

    def import_archive(self, volume_id: str, tar_gz_bytes: bytes) -> DictType[str, Any]:
        return Sandbox.import_volume(volume_id, tar_gz_bytes, **self._kw)

    def backup(self, volume_id: str) -> DictType[str, Any]:
        return Sandbox.backup_volume(volume_id, **self._kw)

    def backups(self, volume_id: str) -> Any:
        return Sandbox.list_volume_backups(volume_id, **self._kw)

    def restore(self, volume_id: str, backup_id: str) -> DictType[str, Any]:
        return Sandbox.restore_volume(volume_id, backup_id, **self._kw)


class SnapshotsResource(_ResourceBase):
    def list(self) -> List[DictType[str, Any]]:
        return Sandbox.list_snapshots(**self._kw)

    def spawn(
        self,
        snapshot_id: str,
        *,
        timeout: int = 300,
        auto_pause: bool = True,
        auto_resume: bool = True,
    ) -> Sandbox:
        return Sandbox.spawn_from_snapshot(
            snapshot_id,
            timeout=timeout,
            auto_pause=auto_pause,
            auto_resume=auto_resume,
            **self._kw,
        )

    def delete(self, snapshot_id: str) -> DictType[str, Any]:
        return Sandbox.delete_snapshot(snapshot_id, **self._kw)

    def exit_list(self) -> List[DictType[str, Any]]:
        return Sandbox.list_exit_snapshots(**self._kw)

    def exit_delete(self, snapshot_id: str) -> DictType[str, Any]:
        return Sandbox.delete_exit_snapshot(snapshot_id, **self._kw)


class CheckpointsResource(_ResourceBase):
    def get(self, checkpoint_id: str) -> DictType[str, Any]:
        return Sandbox.get_checkpoint(checkpoint_id, **self._kw)

    def delete(self, checkpoint_id: str) -> DictType[str, Any]:
        return Sandbox.delete_checkpoint(checkpoint_id, **self._kw)


class ArchivesResource(_ResourceBase):
    def list(self) -> List[DictType[str, Any]]:
        return Sandbox.list_archives(**self._kw)

    def restore(self, archive_id: str) -> DictType[str, Any]:
        return Sandbox.restore_archive(archive_id, **self._kw)

    def delete(self, archive_id: str) -> DictType[str, Any]:
        return Sandbox.delete_archive(archive_id, **self._kw)


class ImagesResource(_ResourceBase):
    def build(
        self,
        image: Union[Image, DictType[str, Any]],
        *,
        on_log: Optional[Callable[[BuildLogEvent], Any]] = None,
        timeout: Optional[float] = 1800,
    ) -> DictType[str, Any]:
        """Build (or reuse from cache) a declarative image and return its record.

        With ``on_log`` the build runs asynchronously on the server and every log line is passed
        to ``on_log(BuildLogEvent)`` as it happens; a failed build raises `TenelisError`
        (reason ``image_build_failed``).

        Example:
            image = Image.base("agent-4g").apt_install("ffmpeg").pip_install("pandas", "matplotlib")
            built = tenelis.images.build(image, on_log=lambda e: print(e.line))
        """
        if on_log is None:
            return Sandbox.build_image(image, **self._kw)
        spec = dict(image.to_dict() if isinstance(image, Image) else image)
        spec["async"] = True
        started = self._c._t.call("POST", "/v1/images/build", json=spec, timeout=120)
        image_id = str(started.get("image_id") or started.get("id") or "")
        if not image_id:
            raise TenelisError(
                f"build returned no image id: {started}",
                reason="internal_error",
                body=started,
            )
        if str(started.get("status") or "") in ("ready", "cached"):
            maybe_await(
                on_log(
                    BuildLogEvent(
                        type="done",
                        status="ready",
                        template_id=str(started.get("template_id") or ""),
                    )
                )
            )
            return started
        final: Optional[BuildLogEvent] = None
        for ev in self._c._t.sse("GET", f"/v1/images/{image_id}/logs", timeout=timeout):
            data = ev.data if isinstance(ev.data, dict) else {"type": "log", "line": str(ev.data)}
            event = BuildLogEvent(
                type=str(data.get("type") or "log"),
                line=str(data.get("line") or ""),
                status=str(data.get("status") or ""),
                template_id=str(data.get("template_id") or ""),
                error=str(data.get("error") or ""),
            )
            maybe_await(on_log(event))
            if event.type == "done":
                final = event
                break
        if final is None or final.status != "ready":
            why = final.error if final is not None else "log stream ended before the build finished"
            raise TenelisError(f"image build {image_id} failed: {why}", reason="image_build_failed")
        return self.get(image_id)

    def from_registry(self, image_ref: str, **kwargs: Any) -> DictType[str, Any]:
        return Sandbox.from_registry_image(image_ref, **kwargs, **self._kw)

    def list(self) -> DictType[str, Any]:
        return Sandbox.list_images(**self._kw)

    def get(self, image_id: str) -> DictType[str, Any]:
        return Sandbox.get_image(image_id, **self._kw)


class RegistriesResource(_ResourceBase):
    def create(self, name: str, **kwargs: Any) -> DictType[str, Any]:
        return Sandbox.create_registry(name, **kwargs, **self._kw)

    def list(self) -> DictType[str, Any]:
        return Sandbox.list_registries(**self._kw)

    def delete(self, registry_id: str) -> DictType[str, Any]:
        return Sandbox.delete_registry(registry_id, **self._kw)


class SecretsResource(_ResourceBase):
    def create(self, name: str, value: str, **kwargs: Any) -> DictType[str, Any]:
        return Sandbox.create_secret(name, value, **kwargs, **self._kw)

    def list(self) -> DictType[str, Any]:
        return Sandbox.list_secrets(**self._kw)

    def update(self, name: str, **kwargs: Any) -> DictType[str, Any]:
        return Sandbox.update_secret(name, **kwargs, **self._kw)

    def delete(self, name: str) -> DictType[str, Any]:
        return Sandbox.delete_secret(name, **self._kw)


class ApprovalsResource(_ResourceBase):
    def list(self, *, status: str = "") -> List[DictType[str, Any]]:
        return Sandbox.list_approvals(status=status, **self._kw)

    def approve(
        self,
        approval_id: str,
        *,
        reason: str = "",
        note: str = "",
        decided_by: str = "operator",
    ) -> DictType[str, Any]:
        return Sandbox.decide_approval(approval_id, True, decided_by=decided_by, reason=reason or note, **self._kw)

    def deny(
        self,
        approval_id: str,
        *,
        reason: str = "",
        note: str = "",
        decided_by: str = "operator",
    ) -> DictType[str, Any]:
        return Sandbox.decide_approval(approval_id, False, decided_by=decided_by, reason=reason or note, **self._kw)

    def decide(
        self,
        approval_id: str,
        approved: Union[bool, str],
        *,
        reason: str = "",
        note: str = "",
        decided_by: str = "operator",
    ) -> DictType[str, Any]:
        is_approved = approved if isinstance(approved, bool) else str(approved).strip().lower() in ("approved", "approve", "true", "yes")
        return Sandbox.decide_approval(
            approval_id,
            is_approved,
            decided_by=decided_by,
            reason=reason or note,
            **self._kw,
        )


class DomainsResource(_ResourceBase):
    def create(self, domain: str, *, validation_method: str = "http") -> DictType[str, Any]:
        return Sandbox.create_domain(domain, validation_method=validation_method, **self._kw)

    def list(self) -> DictType[str, Any]:
        return Sandbox.list_domains(**self._kw)

    def get(self, domain_id: str) -> DictType[str, Any]:
        return Sandbox.get_domain(domain_id, **self._kw)

    def verify(self, domain_id: str) -> DictType[str, Any]:
        return Sandbox.verify_domain(domain_id, **self._kw)

    def delete(self, domain_id: str) -> DictType[str, Any]:
        return Sandbox.delete_domain(domain_id, **self._kw)


class CertificatesResource(_ResourceBase):
    def create(self, name: str, common_name: str, cert_pem: str, key_pem: str) -> DictType[str, Any]:
        return Sandbox.create_certificate(name, common_name, cert_pem, key_pem, **self._kw)

    def list(self) -> DictType[str, Any]:
        return Sandbox.list_certificates(**self._kw)

    def delete(self, cert_id: str) -> DictType[str, Any]:
        return Sandbox.delete_certificate(cert_id, **self._kw)


class WebhooksResource(_ResourceBase):
    def create(
        self,
        target_url: str,
        events: Optional[List[str]] = None,
        *,
        description: str = "",
    ) -> DictType[str, Any]:
        return Sandbox.create_webhook(target_url, events=events, description=description, **self._kw)

    def list(self) -> List[DictType[str, Any]]:
        return Sandbox.list_webhooks(**self._kw)

    def test(self, webhook_id: str) -> DictType[str, Any]:
        return Sandbox.test_webhook(webhook_id, **self._kw)

    def deliveries(self, webhook_id: str) -> Any:
        return Sandbox.webhook_deliveries(webhook_id, **self._kw)

    def delete(self, webhook_id: str) -> DictType[str, Any]:
        return Sandbox.delete_webhook(webhook_id, **self._kw)


class ProxiesResource(_ResourceBase):
    def create(self, name: str, **kwargs: Any) -> DictType[str, Any]:
        return Sandbox.create_proxy(name, **kwargs, **self._kw)

    def list(self) -> List[DictType[str, Any]]:
        return Sandbox.list_proxies(**self._kw)

    def get(self, proxy_id: str) -> DictType[str, Any]:
        return Sandbox.get_proxy(proxy_id, **self._kw)

    def delete(self, proxy_id: str) -> DictType[str, Any]:
        return Sandbox.delete_proxy(proxy_id, **self._kw)


class MeshResource(_ResourceBase):
    def peers(self) -> DictType[str, Any]:
        return Sandbox.mesh_peers(**self._kw)

    def dns(self, name: str) -> DictType[str, Any]:
        return Sandbox.mesh_dns(name, **self._kw)

    def connect(self, peer: str, port: int, **kwargs: Any) -> DictType[str, Any]:
        return Sandbox.mesh_connect(peer, port, **kwargs, **self._kw)

    def proxy(self, peer: str, port: int, subpath: str = "", **kwargs: Any) -> bytes:
        return Sandbox.mesh_proxy(peer, port, subpath, **kwargs, **self._kw)


class SearchResource(_ResourceBase):
    def brave(self, query: str, *, count: int = 5, method: str = "POST") -> DictType[str, Any]:
        return Sandbox.brave_search(query, count=count, method=method, **self._kw)

    def exa(
        self,
        query: str,
        *,
        num_results: int = 5,
        search_type: str = "",
        contents: Optional[DictType[str, Any]] = None,
    ) -> DictType[str, Any]:
        return Sandbox.exa_search(
            query,
            num_results=num_results,
            search_type=search_type,
            contents=contents,
            **self._kw,
        )


class MCPResource(_ResourceBase):
    def composio(
        self,
        method: str,
        params: Optional[DictType[str, Any]] = None,
        *,
        request_id: Any = 1,
    ) -> DictType[str, Any]:
        return Sandbox.composio_mcp(method, params, request_id=request_id, **self._kw)

    def tools(
        self,
        method: str,
        params: Optional[DictType[str, Any]] = None,
        *,
        request_id: Any = 1,
    ) -> DictType[str, Any]:
        return Sandbox.tools_mcp(method, params, request_id=request_id, **self._kw)


class BillingResource(_ResourceBase):
    def invoice(self, *, vat: Optional[float] = None) -> DictType[str, Any]:
        return Sandbox.billing_invoice(vat=vat, **self._kw)

    def per_sandbox(self) -> DictType[str, Any]:
        return Sandbox.billing_per_sandbox(**self._kw)


class AuditResource(_ResourceBase):
    def query(self, **kwargs: Any) -> DictType[str, Any]:
        return Sandbox.query_audit(**kwargs, **self._kw)


class OtelResource(_ResourceBase):
    def get(self) -> DictType[str, Any]:
        return Sandbox.get_otel_settings(**self._kw)

    def configure(self, **kwargs: Any) -> DictType[str, Any]:
        return Sandbox.put_otel_settings(**kwargs, **self._kw)

    def test(self) -> DictType[str, Any]:
        return Sandbox.test_otel_settings(**self._kw)


class PlatformResource(_ResourceBase):
    def whoami(self) -> DictType[str, Any]:
        return Sandbox.whoami(**self._kw)

    def templates(self) -> List[DictType[str, Any]]:
        return Sandbox.list_templates(**self._kw)

    def regions(self) -> List[DictType[str, Any]]:
        return Sandbox.regions(**self._kw)

    def compute_tiers(self) -> DictType[str, Any]:
        return Sandbox.compute_tiers(**self._kw)

    def account(self) -> DictType[str, Any]:
        return Sandbox.account(**self._kw)

    def account_usage(self, *, from_ts: Optional[str] = None, to_ts: Optional[str] = None) -> DictType[str, Any]:
        return Sandbox.account_usage(from_ts=from_ts, to_ts=to_ts, **self._kw)

    def services(self) -> DictType[str, Any]:
        return Sandbox.list_services(**self._kw)

    def claude_managed_agents_config(self, **kwargs: Any) -> DictType[str, Any]:
        return Sandbox.claude_managed_agents_config(**kwargs, **self._kw)


class Tenelis:
    """Unified, developer-friendly Tenelis Cloud client with fluent DSL and resource namespaces.

    Reads `TENELIS_API_KEY` and optional `TENELIS_API_URL` (defaults to `https://api.tenelis.com`).
    """

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        api_url: Optional[str] = None,
        config: Optional[ClientConfig] = None,
    ) -> None:
        self.config = _cfg(config, api_key, api_url)
        self.config.require_key()
        self.domain, self.api_url, self.api_key = (
            self.config.domain,
            self.config.base_url,
            self.config.api_key,
        )
        self._t = shared_sync_transport(self.config)
        self.sandboxes = SandboxesResource(self)
        self.volumes = VolumesResource(self)
        self.snapshots = SnapshotsResource(self)
        self.checkpoints = CheckpointsResource(self)
        self.archives = ArchivesResource(self)
        self.images = ImagesResource(self)
        self.registries = RegistriesResource(self)
        self.secrets = SecretsResource(self)
        self.approvals = ApprovalsResource(self)
        self.domains = DomainsResource(self)
        self.certificates = CertificatesResource(self)
        self.webhooks = WebhooksResource(self)
        self.proxies = ProxiesResource(self)
        self.mesh = MeshResource(self)
        self.search = SearchResource(self)
        self.mcp = MCPResource(self)
        self.billing = BillingResource(self)
        self.audit = AuditResource(self)
        self.otel = OtelResource(self)
        self.platform = PlatformResource(self)

    def create(self, template: Optional[str] = None, **kwargs: Any) -> Sandbox:
        """Create a sandbox with this client's config; same arguments as `Sandbox.create()`."""
        return self.sandboxes.create(template, **kwargs)

    def connect(self, sandbox_id: str, *, timeout: int = 300) -> Sandbox:
        """Attach to an existing sandbox, resuming it if paused."""
        return self.sandboxes.connect(sandbox_id, timeout=timeout)

    def find(self, name: str) -> Optional[Sandbox]:
        """The running or paused sandbox with this name, or ``None``."""
        return Sandbox.find(name, config=self.config)

    def list(self, **filters: Any) -> List[Any]:
        """Your sandboxes; same filters as `Sandbox.list()`."""
        return Sandbox.list(config=self.config, **filters)

    def kill(self, sandbox_id: str) -> None:
        """Delete a sandbox by ID."""
        Sandbox.kill(sandbox_id, config=self.config)

    def close(self) -> None:
        """Close this client's connection pool (optional; pools are shared and reused)."""
        self._t.close()

    def __enter__(self) -> "Tenelis":
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    def sandbox(self, template: Optional[str] = None) -> SandboxBuilder:
        """Start building a sandbox with the fluent DSL (`client.sandbox("agent-4g").timeout(300).start()`).

        With no template the sandbox uses ``agent-4g``, unless ``.image(...)`` or ``.from_image(...)``
        supplies one.
        """
        return SandboxBuilder(self, template=template)
