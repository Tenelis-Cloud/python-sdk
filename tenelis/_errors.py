"""Exceptions raised by the SDK.

Every API error is a `TenelisError` carrying ``status`` (HTTP code), ``reason`` (stable gateway
string such as ``plan_shape_exceeded``), ``retry_after_seconds`` and the parsed ``body``. The
class is chosen from the reason first, then from the status code, so you can catch either the
broad category (`NotFoundError`) or the specific case (`SandboxNotFoundError`).
"""

from __future__ import annotations

import json
from typing import Any, Dict, Optional, Type


class TenelisError(Exception):
    """Base class for every error raised by the SDK."""

    def __init__(
        self,
        message: str,
        *,
        status: int = 0,
        reason: str = "",
        retry_after_seconds: float = 0,
        body: Any = None,
        request_id: str = "",
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        self.reason = reason
        self.retry_after_seconds = retry_after_seconds
        self.body = body
        self.request_id = request_id

    @property
    def retryable(self) -> bool:
        return self.status in (429, 502, 503, 504) and self.reason not in _NOT_RETRYABLE_REASONS


# 4xx ---------------------------------------------------------------------------------------------
class BadRequestError(TenelisError):
    """400: a parameter is missing or invalid."""


class AuthenticationError(TenelisError):
    """401: the API key is missing, unknown, expired or revoked."""


class PaymentRequiredError(TenelisError):
    """402: the balance is used up or the plan does not allow this."""


class InsufficientBalanceError(PaymentRequiredError):
    """402: no balance left (``insufficient_balance``, ``spend_limit_exceeded``, ``payment_required``)."""


class QuotaExceededError(PaymentRequiredError):
    """A plan limit was hit: concurrency, CPU/RAM/disk shape, egress or a sandbox budget."""


class PermissionDeniedError(TenelisError):
    """403: the key lacks a scope, or the project is suspended."""


class AccountSuspendedError(PermissionDeniedError):
    """403 ``account_suspended``: the project was suspended."""


class NotFoundError(TenelisError):
    """404: the resource does not exist."""


class SandboxNotFoundError(NotFoundError):
    """404 for a sandbox ID that does not exist (or was deleted)."""


class PathNotFoundError(NotFoundError):
    """404 for a file or directory inside a sandbox."""


class ConflictError(TenelisError):
    """409: the resource is in a state that does not allow this operation."""


class NameTakenError(ConflictError):
    """409 ``name_taken``: another live sandbox already has this name."""


class PayloadTooLargeError(TenelisError):
    """413: the request body is too large for a single call."""


class RateLimitError(TenelisError):
    """429: too many requests; retried automatically for safe calls."""


class LanguageUnavailableError(BadRequestError):
    """400 ``language_unavailable``: the template has no runtime for this `run_code` language."""


# 5xx / transport -------------------------------------------------------------------------------
class ServerError(TenelisError):
    """5xx: the platform failed to handle the request."""


class ServiceUnavailableError(ServerError):
    """503 / no capacity: try again shortly (``no_capacity``, ``no_healthy_node``, ``unavailable``)."""


class APIConnectionError(TenelisError):
    """The API could not be reached (DNS, TLS, refused or reset connection)."""


class APITimeoutError(APIConnectionError):
    """The API did not answer within ``request_timeout``."""


# Sandbox-side outcomes -------------------------------------------------------------------------
class CommandError(TenelisError):
    """A command run with ``check=True`` exited non-zero or hit its timeout."""

    def __init__(self, message: str, *, exit_code: int = 0, stdout: str = "", stderr: str = "", timed_out: bool = False, **kw: Any) -> None:
        super().__init__(message, **kw)
        self.exit_code = exit_code
        self.stdout = stdout
        self.stderr = stderr
        self.timed_out = timed_out


class CommandTimeoutError(CommandError):
    """A command was killed because it ran longer than its ``timeout``."""


class CodeExecutionError(TenelisError):
    """Code run with ``check=True`` raised an exception inside the sandbox."""


# node_timeout: a create may still finish; retry only deliberately, with the same Idempotency-Key.
_NOT_RETRYABLE_REASONS = {"per_user_sandbox_limit", "concurrency_limit_exceeded", "plan_shape_exceeded", "node_timeout"}

_REASON_ERRORS: Dict[str, Type[TenelisError]] = {
    "unauthorized": AuthenticationError,
    "missing_api_key": AuthenticationError,
    "insufficient_balance": InsufficientBalanceError,
    "spend_limit_exceeded": InsufficientBalanceError,
    "payment_required": InsufficientBalanceError,
    "billing_account_required": InsufficientBalanceError,
    "concurrency_limit_exceeded": QuotaExceededError,
    "plan_shape_exceeded": QuotaExceededError,
    "egress_limit_exceeded": QuotaExceededError,
    "sandbox_budget_exhausted": QuotaExceededError,
    "account_suspended": AccountSuspendedError,
    "name_taken": NameTakenError,
    "language_unavailable": LanguageUnavailableError,
    "payload_too_large": PayloadTooLargeError,
    "rate_limited": RateLimitError,
    "create_rate_limited": RateLimitError,
    "no_capacity": ServiceUnavailableError,
    "no_healthy_node": ServiceUnavailableError,
    "unavailable": ServiceUnavailableError,
    "node_unavailable": ServiceUnavailableError,
}

_STATUS_ERRORS: Dict[int, Type[TenelisError]] = {
    400: BadRequestError,
    401: AuthenticationError,
    402: PaymentRequiredError,
    403: PermissionDeniedError,
    404: NotFoundError,
    409: ConflictError,
    413: PayloadTooLargeError,
    422: BadRequestError,
    429: RateLimitError,
    503: ServiceUnavailableError,
}


def error_class(status: int, reason: str, path: str = "") -> Type[TenelisError]:
    if reason in _REASON_ERRORS:
        return _REASON_ERRORS[reason]
    if status == 404:
        if "/fs/" in path or "/files" in path or path.endswith("/lsp"):
            return PathNotFoundError
        if path.startswith("/v1/sandboxes/"):
            return SandboxNotFoundError
    cls = _STATUS_ERRORS.get(status)
    if cls:
        return cls
    if status >= 500:
        return ServerError
    return TenelisError


def error_from_response(method: str, path: str, status: int, body: bytes, headers: Any) -> TenelisError:
    """Build the right exception from an HTTP error response."""
    text = body.decode("utf-8", errors="replace") if body else ""
    parsed: Any = {}
    reason, msg = "", text.strip() or f"HTTP {status}"
    try:
        parsed = json.loads(text) if text else {}
        if isinstance(parsed, dict):
            reason = str(parsed.get("reason") or "")
            msg = str(parsed.get("message") or parsed.get("error") or msg)
    except ValueError:
        parsed = text
    if status == 403 and not reason and "error code: 1010" in text:
        reason = "user_agent_blocked"
        msg = (
            "the edge blocked this request's User-Agent (Cloudflare error 1010); "
            "use the default or a descriptive one, e.g. ClientConfig(user_agent='my-app/1.0')"
        )
    retry_after: float = 0
    try:
        ra = headers.get("Retry-After") if headers is not None else None
        retry_after = float(ra or (parsed.get("retry_after_seconds") if isinstance(parsed, dict) else 0) or 0)
    except (TypeError, ValueError, AttributeError):
        retry_after = 0
    request_id = ""
    if headers is not None:
        request_id = headers.get("X-Request-Id") or headers.get("CF-Ray") or ""
    cls = error_class(status, reason, path)
    label = f"{status} {reason}".strip()
    return cls(
        f"{method} {path} failed ({label}): {msg}",
        status=status,
        reason=reason,
        retry_after_seconds=retry_after,
        body=parsed,
        request_id=request_id,
    )


def raise_for_reason(reason: str, message: str, *, status: int = 0, body: Optional[Any] = None) -> None:
    raise error_class(status, reason)(message, status=status, reason=reason, body=body)
