"""Client configuration shared by the sync and async clients."""

from __future__ import annotations

import os
import urllib.parse
from dataclasses import dataclass, field, replace
from typing import Dict, Optional

DEFAULT_API_URL = "https://api.tenelis.com"


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, "") or default)
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, "") or default)
    except ValueError:
        return default


@dataclass(frozen=True)
class ClientConfig:
    """How the SDK talks to the Tenelis API. Every field has an environment-variable default.

    Example:
        from tenelis import ClientConfig, Sandbox

        config = ClientConfig(request_timeout=30, max_retries=5, proxy="http://proxy.internal:3128")
        sandbox = Sandbox.create(config=config)

    Fields:
        api_key: ``tnl_...`` key (``TENELIS_API_KEY``). Create one at https://console.tenelis.com.
        api_url: API base URL (``TENELIS_API_URL``, default ``https://api.tenelis.com``).
        console_url: Console base URL for sign-up and agent identity (``TENELIS_CONSOLE_URL``);
            derived from ``api_url`` when empty.
        request_timeout: Seconds to wait for an API response (``TENELIS_REQUEST_TIMEOUT``, 60).
            Commands have their own ``timeout``; streams and file transfers are not cut off by it.
        connect_timeout: Seconds to establish a connection (``TENELIS_CONNECT_TIMEOUT``, 10).
        max_retries: Retries for idempotent calls on 429/502/503/504 and network errors
            (``TENELIS_MAX_RETRIES``, 3). ``Retry-After`` is honoured.
        backoff_factor: Base of the exponential backoff in seconds (0.25 → 0.25, 0.5, 1, 2 ...).
        max_connections: Size of the HTTP connection pool (``TENELIS_MAX_CONNECTIONS``, 100).
        proxy: HTTP(S) proxy URL. Defaults to ``HTTPS_PROXY``/``HTTP_PROXY`` (honouring ``NO_PROXY``).
        http_backend: ``"curl_cffi"`` (default) sends requests through curl with a Chrome TLS and
            HTTP/2 fingerprint, so the API's edge sees a browser; ``"standard"`` uses urllib3 (sync)
            and aiohttp (async) instead (``TENELIS_HTTP_BACKEND``).
        impersonate: Browser fingerprint for the curl_cffi backend (``TENELIS_IMPERSONATE``, ``"chrome"``).
        user_agent: ``User-Agent`` sent with every request, WebSockets included
            (``TENELIS_USER_AGENT``; default a desktop Chrome User-Agent). The SDK version goes in ``X-Tenelis-SDK``.
        headers: Extra headers sent with every request.
        verify_ssl: Verify TLS certificates (default True). A path to a CA bundle also works.
        debug: Log every request at DEBUG level on the ``tenelis`` logger (``TENELIS_DEBUG=1``).
        telemetry: Emit OpenTelemetry spans when ``opentelemetry-api`` is installed
            (``TENELIS_TELEMETRY``, default on when available).
    """

    api_key: str = ""
    api_url: str = ""
    console_url: str = ""
    request_timeout: float = 60.0
    connect_timeout: float = 10.0
    max_retries: int = 3
    backoff_factor: float = 0.25
    max_connections: int = 100
    proxy: Optional[str] = None
    http_backend: str = "curl_cffi"
    impersonate: str = "chrome"
    user_agent: str = ""
    headers: Dict[str, str] = field(default_factory=dict)
    verify_ssl: object = True
    debug: bool = False
    telemetry: Optional[bool] = None

    @classmethod
    def from_env(cls, **overrides: object) -> "ClientConfig":
        """A config built from environment variables, with explicit ``overrides`` on top."""
        base = cls(
            api_key=os.environ.get("TENELIS_API_KEY", ""),
            api_url=os.environ.get("TENELIS_API_URL", ""),
            console_url=os.environ.get("TENELIS_CONSOLE_URL", ""),
            request_timeout=_env_float("TENELIS_REQUEST_TIMEOUT", 60.0),
            connect_timeout=_env_float("TENELIS_CONNECT_TIMEOUT", 10.0),
            max_retries=_env_int("TENELIS_MAX_RETRIES", 3),
            max_connections=_env_int("TENELIS_MAX_CONNECTIONS", 100),
            user_agent=os.environ.get("TENELIS_USER_AGENT", ""),
            http_backend=os.environ.get("TENELIS_HTTP_BACKEND", "") or "curl_cffi",
            impersonate=os.environ.get("TENELIS_IMPERSONATE", "") or "chrome",
            debug=os.environ.get("TENELIS_DEBUG", "").lower() in ("1", "true", "yes"),
            telemetry=None if not os.environ.get("TENELIS_TELEMETRY") else os.environ["TENELIS_TELEMETRY"].lower() in ("1", "true", "yes"),
        )
        clean = {k: v for k, v in overrides.items() if v is not None and v != ""}
        return replace(base, **clean) if clean else base  # type: ignore[arg-type]

    def with_overrides(self, **overrides: object) -> "ClientConfig":
        clean = {k: v for k, v in overrides.items() if v is not None and v != ""}
        return replace(self, **clean) if clean else self  # type: ignore[arg-type]

    @property
    def base_url(self) -> str:
        return (self.api_url or DEFAULT_API_URL).rstrip("/")

    @property
    def domain(self) -> str:
        host = (urllib.parse.urlparse(self.base_url).hostname or "").lower()
        if not host or host in ("localhost", "127.0.0.1", "::1"):
            return "tenelis.com"
        return host[4:] if host.startswith("api.") and len(host) > 4 else host

    @property
    def console_base(self) -> str:
        return (self.console_url or f"https://console.{self.domain}").rstrip("/")

    def require_key(self) -> str:
        if not self.api_key:
            from ._errors import AuthenticationError

            raise AuthenticationError(
                "No API key: set TENELIS_API_KEY or pass api_key=... (create one at https://console.tenelis.com)",
                status=401,
                reason="missing_api_key",
            )
        return self.api_key

    def cache_key(self) -> tuple:
        return (
            self.base_url,
            self.api_key,
            self.request_timeout,
            self.connect_timeout,
            self.max_retries,
            self.backoff_factor,
            self.max_connections,
            self.proxy,
            self.http_backend,
            self.impersonate,
            self.user_agent,
            tuple(sorted(self.headers.items())),
            str(self.verify_ssl),
            self.debug,
            self.telemetry,
        )


def resolve_config(
    config: Optional[ClientConfig] = None,
    *,
    api_key: Optional[str] = None,
    api_url: Optional[str] = None,
) -> ClientConfig:
    """Combine an explicit config, per-call ``api_key``/``api_url`` and the environment."""
    if config is None:
        return ClientConfig.from_env(api_key=api_key, api_url=api_url)
    cfg = config
    if not cfg.api_key or not cfg.api_url:
        env = ClientConfig.from_env()
        cfg = cfg.with_overrides(api_key=cfg.api_key or env.api_key, api_url=cfg.api_url or env.api_url)
    return cfg.with_overrides(api_key=api_key, api_url=api_url)
