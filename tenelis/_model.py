"""Base class for typed API results.

Every typed result is a ``dict`` (so ``res["sandboxID"]``, ``res.get(...)`` and ``json.dumps(res)``
keep working) with typed, documented attributes on top (``res.sandbox_id``). Fields the API adds
later are still available through the mapping interface.
"""

from __future__ import annotations

import re
from typing import Any, ClassVar, Dict, List, Optional, Tuple, Type, TypeVar

M = TypeVar("M", bound="Model")

_CAMEL = re.compile(r"(?<=[a-z0-9])([A-Z])")


def snake(name: str) -> str:
    """``sandboxID`` -> ``sandbox_id``, ``startedAt`` -> ``started_at``, ``cpuCount`` -> ``cpu_count``."""
    s = name.replace("ID", "Id").replace("URL", "Url").replace("CPU", "Cpu").replace("MB", "Mb").replace("TLS", "Tls")
    return _CAMEL.sub(r"_\1", s).replace("-", "_").lower()


class Model(dict):
    """A typed view over a JSON object returned by the API."""

    #: JSON key -> (python attribute, model class for nested objects, is_list)
    _fields: ClassVar[Dict[str, Tuple[str, Optional[str], bool]]] = {}

    def __init__(self, data: Optional[Dict[str, Any]] = None, **kw: Any) -> None:
        super().__init__(data or {}, **kw)

    def __getattr__(self, attr: str) -> Any:
        # Attribute access for fields not declared as properties (e.g. added to the API later).
        if attr.startswith("__"):
            raise AttributeError(attr)
        for key in (attr, _camel_guess(attr)):
            if key in self:
                return self[key]
        for key, (py, _, _) in type(self)._fields.items():
            if py == attr:
                return self.get(key)
        raise AttributeError(f"{type(self).__name__} has no field {attr!r}")

    def _get(self, key: str, model: Optional[str] = None, is_list: bool = False) -> Any:
        val = self.get(key)
        if val is None or model is None:
            return val
        cls = resolve_model(model)
        if cls is None:
            return val
        if is_list and isinstance(val, list):
            return [cls(v) if isinstance(v, dict) and not isinstance(v, cls) else v for v in val]
        if isinstance(val, dict) and not isinstance(val, cls):
            return cls(val)
        return val

    def to_dict(self) -> Dict[str, Any]:
        return dict(self)

    def __repr__(self) -> str:
        shown = []
        for key, (py, _, _) in type(self)._fields.items():
            if key in self:
                v = self[key]
                r = repr(v)
                shown.append(f"{py}={r if len(r) <= 60 else r[:57] + '...'}")
            if len(shown) >= 8:
                shown.append("...")
                break
        if not type(self)._fields:
            return f"{type(self).__name__}({dict.__repr__(self)})"
        return f"{type(self).__name__}({', '.join(shown)})"

    @classmethod
    def parse(cls: Type[M], data: Any) -> Any:
        if isinstance(data, dict):
            return cls(data)
        if isinstance(data, list):
            return [cls(d) if isinstance(d, dict) else d for d in data]
        return data


def _camel_guess(attr: str) -> str:
    parts = attr.split("_")
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:])


_REGISTRY: Dict[str, Type[Model]] = {}


def register(cls: Type[M]) -> Type[M]:
    _REGISTRY[cls.__name__] = cls
    return cls


def resolve_model(name: str) -> Optional[Type[Model]]:
    if not _REGISTRY:
        from . import models  # noqa: F401  (populates the registry)
    return _REGISTRY.get(name)


# Route table: filled by the generated models module.
_ROUTES: List[Tuple[str, "re.Pattern[str]", str, bool]] = []


def add_routes(routes: List[Tuple[str, str, str, bool]]) -> None:
    for method, template, model, is_list in routes:
        rx = "^" + re.sub(r"\\\{[^}]+\\\}", r"[^/]+", re.escape(template)) + "$"
        _ROUTES.append((method, re.compile(rx), model, is_list))


def type_response(method: str, path: str, data: Any) -> Any:
    """Wrap a decoded JSON response in its typed model, chosen by route."""
    if not isinstance(data, (dict, list)):
        return data
    if not _ROUTES:
        from . import models  # noqa: F401
    p = path.split("?", 1)[0]
    for m, rx, model, is_list in _ROUTES:
        if m == method and rx.match(p):
            cls = resolve_model(model)
            if cls is None:
                return data
            if is_list and isinstance(data, list):
                return [cls(d) if isinstance(d, dict) else d for d in data]
            if isinstance(data, dict):
                return cls(data)
            return data
    return data
