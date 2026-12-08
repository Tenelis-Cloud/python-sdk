"""Small shared types and helpers used by both the sync and async clients."""

from __future__ import annotations

import functools
from dataclasses import dataclass
from typing import Any, Callable, Optional


@dataclass
class SecretRule:
    """A credential the egress broker injects into matching outbound requests.

    The real value stays on the host: the sandbox only ever sees a placeholder, and the broker
    adds ``header: prefix + value`` to requests for ``domain``.
    """

    name: str
    domain: str
    header: str
    value: str
    prefix: str = ""

    @classmethod
    def for_llm_provider(cls, provider: str, api_key: str, *, domain: str = "") -> "SecretRule":
        """A rule for a known LLM or search provider so agents in the VM can call it without the key.

        Providers: openai, anthropic, google, deepseek, xai, openrouter, exa, brave (or pass ``domain``).
        """
        specs = {
            "openai": ("api.openai.com", "Authorization", "Bearer "),
            "anthropic": ("api.anthropic.com", "x-api-key", ""),
            "google": ("generativelanguage.googleapis.com", "x-goog-api-key", ""),
            "deepseek": ("api.deepseek.com", "Authorization", "Bearer "),
            "xai": ("api.x.ai", "Authorization", "Bearer "),
            "openrouter": ("openrouter.ai", "Authorization", "Bearer "),
            "exa": ("api.exa.ai", "x-api-key", ""),
            "brave": ("api.search.brave.com", "X-Subscription-Token", ""),
        }
        p = provider.strip().lower()
        if p not in specs and not domain:
            raise ValueError(f"unknown provider {provider!r}; pass domain= or use one of {sorted(specs)}")
        default_domain, hdr, pfx = specs.get(p, (domain, "Authorization", "Bearer "))
        return cls(name=f"provider-{p}", domain=domain or default_domain, header=hdr, value=api_key, prefix=pfx)


@dataclass
class VolumeMount:
    """A persistent volume mounted into a sandbox at ``mount_path``."""

    volume_id: str
    mount_path: str = "/workspace"
    read_only: bool = False


class hybridmethod:
    """A method that works on an instance (``sandbox.kill()``) and on the class (``Sandbox.kill(id)``).

    Define the instance version with ``@hybridmethod`` and the class version with
    ``@name.classmethod_variant`` under the same name.
    """

    def __init__(self, fget: Callable[..., Any]) -> None:
        self._inst = fget
        self._cls: Optional[Callable[..., Any]] = None
        functools.update_wrapper(self, fget)  # type: ignore[arg-type]

    def classmethod_variant(self, fcls: Callable[..., Any]) -> "hybridmethod":
        self._cls = fcls
        return self

    def __get__(self, obj: Any, objtype: Any = None) -> Callable[..., Any]:
        if obj is None:
            if self._cls is None:
                raise AttributeError("no class-level variant")
            return functools.partial(self._cls, objtype)
        return functools.partial(self._inst, obj)
