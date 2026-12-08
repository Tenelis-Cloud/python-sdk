"""Logging and optional OpenTelemetry tracing for API calls.

- Every request is logged at DEBUG level on the ``tenelis`` logger (method, path, status, duration).
  Turn it on with ``ClientConfig(debug=True)``, ``TENELIS_DEBUG=1`` or ``logging.getLogger("tenelis").setLevel(logging.DEBUG)``.
- When ``opentelemetry-api`` is installed (``pip install 'tenelis[otel]'``), each request becomes a
  client span named ``tenelis <METHOD> <route>`` with HTTP attributes, nested under your current span.
  Disable with ``ClientConfig(telemetry=False)`` or ``TENELIS_TELEMETRY=0``.
"""

from __future__ import annotations

import contextlib
import logging
import re
from typing import Any, Iterator, Optional

logger = logging.getLogger("tenelis")

_ID_SEGMENT = re.compile(r"/(?=[A-Za-z0-9_-]*\d)[A-Za-z0-9_-]{10,}(?=/|$)")

try:  # optional dependency
    from opentelemetry import trace as _otel_trace
    from opentelemetry.trace import SpanKind as _SpanKind
    from opentelemetry.trace import Status as _Status
    from opentelemetry.trace import StatusCode as _StatusCode

    _tracer: Optional[Any] = _otel_trace.get_tracer("tenelis")
except Exception:  # pragma: no cover - not installed
    _tracer = None


def route_of(path: str) -> str:
    """``/v1/sandboxes/i3k.../fs/read?path=x`` -> ``/v1/sandboxes/{id}/fs/read`` (low-cardinality span name)."""
    return _ID_SEGMENT.sub("/{id}", path.split("?", 1)[0])


def enable_debug_logging() -> None:
    if not logger.handlers and not logging.getLogger().handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s tenelis %(levelname)s %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)


@contextlib.contextmanager
def span(method: str, path: str, base_url: str, enabled: Optional[bool]) -> Iterator[Any]:
    """Context manager wrapping one API call in an OpenTelemetry span (no-op without OTel)."""
    if _tracer is None or enabled is False:
        yield None
        return
    route = route_of(path)
    with _tracer.start_as_current_span(f"tenelis {method} {route}", kind=_SpanKind.CLIENT) as sp:
        sp.set_attribute("http.request.method", method)
        sp.set_attribute("url.template", route)
        sp.set_attribute("server.address", base_url.split("://", 1)[-1])
        sp.set_attribute("rpc.system", "tenelis")
        yield sp


def record_status(sp: Any, status: int) -> None:
    if sp is None:
        return
    sp.set_attribute("http.response.status_code", status)
    if status >= 400:
        sp.set_status(_Status(_StatusCode.ERROR))


def record_error(sp: Any, exc: BaseException) -> None:
    if sp is None:
        return
    sp.record_exception(exc)
    sp.set_status(_Status(_StatusCode.ERROR, str(exc)[:200]))
