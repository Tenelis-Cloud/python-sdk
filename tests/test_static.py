"""Checks that need no server: generated code is current, every API path exists, errors and config."""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

import pytest

from tenelis import ClientConfig, models
from tenelis._errors import (
    AuthenticationError,
    InsufficientBalanceError,
    NotFoundError,
    PathNotFoundError,
    QuotaExceededError,
    SandboxNotFoundError,
    ServerError,
    error_from_response,
)
from tenelis._model import type_response

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = ROOT / "openapi.json"  # copy of docs/openapi.json, kept in this repo so CI checks the contract


def test_sync_package_is_generated_from_async_source():
    res = subprocess.run([sys.executable, "scripts/unasync.py", "--check"], cwd=ROOT, capture_output=True, text=True)
    assert res.returncode == 0, res.stdout + res.stderr


def _sdk_paths():
    paths = set()
    for f in (ROOT / "tenelis" / "_async").glob("*.py"):
        for m in re.finditer(r'"(GET|POST|PUT|PATCH|DELETE)",\s*f?"(/v1/[^"]+)"', f.read_text()):
            paths.add((m.group(1), m.group(2)))
        for m in re.finditer(r'self\._p\(\s*f?"([^"]*)"', f.read_text()):
            paths.add(("ANY", m.group(1)))
    return paths


def _template_rx(template: str) -> "re.Pattern[str]":
    return re.compile("^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(template)) + "$")


@pytest.mark.skipif(not SPEC.exists(), reason="OpenAPI spec not available")
def test_every_sdk_path_exists_in_openapi():
    spec = json.loads(SPEC.read_text())
    routes = [(m.upper(), _template_rx(p)) for p, item in spec["paths"].items() for m in item]
    missing = []
    for method, path in sorted(_sdk_paths()):
        if method == "ANY":
            continue
        concrete = re.sub(r"\{(suffix|q)\}$", "", path)  # trailing query-string placeholders
        concrete = re.sub(r"\{[^}]+\}", "x", concrete).split("?", 1)[0]
        if not any(m == method and rx.match(concrete) for m, rx in routes):
            missing.append(f"{method} {path}")
    assert not missing, "SDK calls paths missing from openapi.json:\n" + "\n".join(missing)


# Endpoints the SDK reaches through helpers (``self._p(...)``) that the regex above cannot see.
CONTRACT = [
    ("GET", "/v1/sandboxes/{id}/files"),
    ("PUT", "/v1/sandboxes/{id}/files"),
    ("GET", "/v1/sandboxes/{id}/files/archive"),
    ("POST", "/v1/sandboxes/{id}/files/archive"),
    ("GET", "/v1/sandboxes/{id}/fs/watch"),
    ("GET", "/v1/sandboxes/{id}/fs/stat"),
    ("POST", "/v1/sandboxes/{id}/fs/chmod"),
    ("POST", "/v1/sandboxes/{id}/fs/find"),
    ("POST", "/v1/sandboxes/{id}/processes"),
    ("GET", "/v1/sandboxes/{id}/processes"),
    ("GET", "/v1/sandboxes/{id}/processes/{pid}"),
    ("GET", "/v1/sandboxes/{id}/processes/{pid}/events"),
    ("GET", "/v1/sandboxes/{id}/processes/{pid}/output"),
    ("POST", "/v1/sandboxes/{id}/processes/{pid}/stdin"),
    ("POST", "/v1/sandboxes/{id}/processes/{pid}/stdin/close"),
    ("POST", "/v1/sandboxes/{id}/processes/{pid}/signal"),
    ("GET", "/v1/sandboxes/{id}/terminal"),
    ("POST", "/v1/sandboxes/{id}/code/run"),
    ("GET", "/v1/sandboxes/{id}/desktop/screen"),
    ("GET", "/v1/sandboxes/{id}/desktop/cursor"),
    ("POST", "/v1/sandboxes/{id}/desktop/mouse"),
    ("GET", "/v1/sandboxes/{id}/desktop/windows"),
    ("POST", "/v1/sandboxes/{id}/desktop/windows/{window_id}/focus"),
    ("POST", "/v1/sandboxes/{id}/desktop/open"),
    ("GET", "/v1/images/{image_id}/logs"),
]


@pytest.mark.skipif(not SPEC.exists(), reason="OpenAPI spec not available")
@pytest.mark.parametrize("method,path", CONTRACT)
def test_contract_endpoint_in_openapi(method, path):
    spec = json.loads(SPEC.read_text())
    concrete = re.sub(r"\{[^}]+\}", "x", path)
    assert any(m.upper() == method and _template_rx(p).match(concrete) for p, item in spec["paths"].items() for m in item), f"{method} {path}"


@pytest.mark.parametrize(
    "status,reason,path,cls",
    [
        (404, "not_found", "/v1/sandboxes/abc", SandboxNotFoundError),
        (404, "not_found", "/v1/sandboxes/abc/files", PathNotFoundError),
        (404, "not_found", "/v1/sandboxes/abc/lsp", PathNotFoundError),
        (404, "not_found", "/v1/volumes/x", NotFoundError),
        (402, "spend_limit_exceeded", "/v1/sandboxes", InsufficientBalanceError),
        (402, "plan_shape_exceeded", "/v1/sandboxes", QuotaExceededError),
        (401, "unauthorized", "/v1/sandboxes", AuthenticationError),
        (500, "internal_error", "/v1/sandboxes", ServerError),
    ],
)
def test_error_mapping(status, reason, path, cls):
    body = json.dumps({"code": status, "reason": reason, "message": "m"}).encode()
    err = error_from_response("GET", path, status, body, {"Retry-After": "2"})
    assert type(err) is cls and err.reason == reason and err.retry_after_seconds == 2


def test_config_env_and_overrides(monkeypatch):
    monkeypatch.setenv("TENELIS_API_KEY", "tnl_env")
    monkeypatch.setenv("TENELIS_REQUEST_TIMEOUT", "12")
    cfg = ClientConfig.from_env(max_retries=7)
    assert (cfg.api_key, cfg.request_timeout, cfg.max_retries) == ("tnl_env", 12.0, 7)
    assert cfg.base_url == "https://api.tenelis.com" and cfg.console_base == "https://console.tenelis.com"
    assert ClientConfig(api_url="https://api.example.eu").domain == "example.eu"


def test_models_are_dicts_with_typed_attributes():
    info = type_response("GET", "/v1/sandboxes/i123456789012345/", {"sandbox_id": "s", "status": "running"})
    raw = type_response("GET", "/v1/sandboxes/i1234567890123456", {"sandbox_id": "s", "status": "running", "new_field": 1})
    assert isinstance(raw, models.GetSandboxDetailsResponse)
    assert raw.sandbox_id == "s" and raw["new_field"] == 1 and json.loads(json.dumps(raw))["status"] == "running"
    assert info == {"sandbox_id": "s", "status": "running"}


def test_edge_user_agent_block_is_explained():
    err = error_from_response("POST", "/v1/sandboxes", 403, b"error code: 1010", {})
    assert err.reason == "user_agent_blocked" and "user_agent=" in str(err)
