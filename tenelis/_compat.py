"""Function-style HTTP helpers kept for the serverless (`app.py`), admin and CLI modules.

They run on the pooled sync transport, so they get connection reuse, retries and typed errors.
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

from ._config import ClientConfig, resolve_config
from ._transport_sync import shared_sync_transport


def _resolve_api(api_url: Optional[str] = None, api_key: Optional[str] = None) -> Tuple[str, str, str]:
    """``(domain, api_url, api_key)`` from arguments, the default config and the environment."""
    from ._async.sandbox import _DEFAULT_CONFIG

    cfg = resolve_config(_DEFAULT_CONFIG, api_key=api_key, api_url=api_url)
    cfg.require_key()
    return cfg.domain, cfg.base_url, cfg.api_key


def _config_for(url: str, api_key: str) -> ClientConfig:
    from ._async.sandbox import _DEFAULT_CONFIG

    base = resolve_config(_DEFAULT_CONFIG, api_key=api_key)
    if url.startswith(base.base_url):
        return base
    from urllib.parse import urlparse

    p = urlparse(url)
    return base.with_overrides(api_url=f"{p.scheme}://{p.netloc}")


def _http_raw(
    method: str,
    url: str,
    api_key: str,
    *,
    data: Optional[bytes] = None,
    content_type: Optional[str] = None,
    extra_headers: Optional[Dict[str, str]] = None,
    timeout: float = 30,
    idempotent: bool = False,
    **_: Any,
) -> bytes:
    headers = dict(extra_headers or {})
    if content_type:
        headers["Content-Type"] = content_type
    t = shared_sync_transport(_config_for(url, api_key))
    return t.request(method, url, data=data, headers=headers or None, timeout=timeout, idempotent=idempotent).content


def _http_json(
    method: str,
    url: str,
    api_key: str,
    *,
    body: Optional[Any] = None,
    extra_headers: Optional[Dict[str, str]] = None,
    timeout: float = 30,
    idempotent: bool = False,
) -> Any:
    t = shared_sync_transport(_config_for(url, api_key))
    return t.call(method, url, json=body, headers=extra_headers, timeout=timeout, idempotent=idempotent)
