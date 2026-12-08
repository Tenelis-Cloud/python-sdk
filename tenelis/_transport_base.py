"""Pieces shared by the sync (urllib3) and async (aiohttp) transports."""

from __future__ import annotations

import json
import random
import urllib.parse
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, Mapping, Optional, Tuple, Union

from ._config import ClientConfig
from ._errors import TenelisError, error_from_response

try:
    from importlib.metadata import version as _pkg_version

    __version__ = _pkg_version("tenelis")
except Exception:  # running from a source checkout
    __version__ = "0.0.0+local"

# Browser-like default: the edge rejects some generic client User-Agents. The SDK still identifies
# itself (and its version) in X-Tenelis-SDK. Override with ClientConfig(user_agent=...).
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36"
SDK_ID = f"tenelis-python/{__version__}"

RETRY_STATUSES = frozenset({429, 502, 503, 504})
SAFE_METHODS = frozenset({"GET", "HEAD", "DELETE", "OPTIONS", "PUT"})

QueryValue = Union[str, int, float, bool, None, Iterable[Union[str, int]]]
Params = Optional[Mapping[str, QueryValue]]


class CaseInsensitiveDict(dict):
    """Minimal case-insensitive header mapping."""

    def __init__(self, items: Iterable[Tuple[str, str]] = ()) -> None:
        super().__init__()
        for k, v in items:
            self[k] = v

    def __setitem__(self, key: str, value: str) -> None:
        super().__setitem__(key.lower(), value)

    def __getitem__(self, key: str) -> str:
        return super().__getitem__(key.lower())

    def get(self, key: str, default: Any = None) -> Any:  # type: ignore[override]
        return super().get(key.lower(), default)

    def __contains__(self, key: object) -> bool:
        return super().__contains__(str(key).lower())


@dataclass
class Response:
    """A fully read HTTP response."""

    status: int
    headers: CaseInsensitiveDict
    content: bytes
    method: str = ""
    path: str = ""

    def json(self) -> Any:
        if not self.content:
            return {}
        return json.loads(self.content.decode("utf-8"))

    @property
    def text(self) -> str:
        return self.content.decode("utf-8", errors="replace")

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300


@dataclass
class SSEEvent:
    """One server-sent event: ``event`` name, ``id`` and parsed JSON ``data`` (or raw text)."""

    data: Any
    event: str = "message"
    id: str = ""
    raw: str = field(default="", repr=False)


class SSEParser:
    """Incremental text/event-stream parser."""

    def __init__(self) -> None:
        self._event = "message"
        self._id = ""
        self._data: list = []

    def feed_line(self, line: str) -> Optional[SSEEvent]:
        line = line.rstrip("\r\n")
        if line == "":
            if not self._data:
                self._event = "message"
                return None
            raw = "\n".join(self._data)
            self._data = []
            try:
                data: Any = json.loads(raw)
            except ValueError:
                data = raw
            ev = SSEEvent(data=data, event=self._event, id=self._id, raw=raw)
            self._event = "message"
            return ev
        if line.startswith(":"):
            return None
        name, _, value = line.partition(":")
        value = value[1:] if value.startswith(" ") else value
        if name == "data":
            self._data.append(value)
        elif name == "event":
            self._event = value
        elif name == "id":
            self._id = value
        return None

    def flush(self) -> Optional[SSEEvent]:
        return self.feed_line("")


def build_url(cfg: ClientConfig, path: str, params: Params = None) -> str:
    if path.startswith("http://") or path.startswith("https://"):
        url = path
    else:
        url = cfg.base_url + (path if path.startswith("/") else "/" + path)
    if params:
        pairs = []
        for k, v in params.items():
            if v is None:
                continue
            if isinstance(v, bool):
                pairs.append((k, "true" if v else "false"))
            elif isinstance(v, (list, tuple, set)):
                pairs.extend((k, str(x)) for x in v)
            else:
                pairs.append((k, str(v)))
        if pairs:
            url += ("&" if "?" in url else "?") + urllib.parse.urlencode(pairs)
    return url


def base_headers(cfg: ClientConfig, extra: Optional[Mapping[str, str]] = None) -> Dict[str, str]:
    h = {"User-Agent": cfg.user_agent or USER_AGENT, "X-Tenelis-SDK": SDK_ID, "Accept-Encoding": "gzip"}
    if cfg.api_key:
        h["X-API-Key"] = cfg.api_key
    h.update(cfg.headers)
    if extra:
        h.update({k: v for k, v in extra.items() if v is not None})
    return h


def encode_json(body: Any) -> bytes:
    return json.dumps(body, separators=(",", ":"), default=_json_default).encode("utf-8")


def _json_default(o: Any) -> Any:
    if hasattr(o, "to_dict"):
        return o.to_dict()
    if hasattr(o, "__dataclass_fields__"):
        from dataclasses import asdict

        return asdict(o)
    raise TypeError(f"Object of type {type(o).__name__} is not JSON serializable")


def can_retry(method: str, idempotent: bool, replayable_body: bool) -> bool:
    return replayable_body and (idempotent or method.upper() in SAFE_METHODS)


def backoff_delay(cfg: ClientConfig, attempt: int, err: Optional[TenelisError] = None) -> float:
    if err is not None and err.retry_after_seconds:
        return min(float(err.retry_after_seconds), 30.0)
    base = cfg.backoff_factor * (2**attempt)
    return min(base + random.uniform(0, base / 2), 20.0)


def to_error(method: str, path: str, status: int, body: bytes, headers: Any) -> TenelisError:
    return error_from_response(method, path.split("?", 1)[0], status, body, headers)


def path_only(url_or_path: str, cfg: ClientConfig) -> str:
    if url_or_path.startswith(cfg.base_url):
        return url_or_path[len(cfg.base_url) :] or "/"
    return url_or_path
