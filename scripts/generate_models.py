#!/usr/bin/env python3
"""Generate ``tenelis/models.py`` (typed API results) from the gateway's OpenAPI spec.

    python3 scripts/generate_models.py [path/to/openapi.json]

Every component schema and every inline 2xx JSON response becomes a ``Model`` (a ``dict`` with
typed properties), and a route table maps ``(method, path template)`` to the model so the
transport can type every response automatically.
"""

from __future__ import annotations

import json
import keyword
import pathlib
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent.parent / "docs" / "openapi.json"
OUT = ROOT / "tenelis" / "models.py"

# Component schemas that are request bodies, or that the SDK defines itself with richer behaviour.
SKIP = {"APIError", "CodeResult", "ExecResult", "SecretRule"}
RENAME = {
    "Sandbox": "SandboxSummary",
    "CloudBucketMount": "BucketMountInfo",
    "CloudBucketMountModel": "BucketMount",
    "DurableWorkflow": "WorkflowInfo",
    "TaskQueue": "TaskQueueInfo",
    "QueueDepthAutoscaler": "AutoscalerInfo",
    "VolumesFileEntry": "VolumeFileEntry",
    "VolumesVolumeMeta": "VolumeInfo",
    "Volume": "VolumeRecord",
    "S3storeObjectInfo": "ObjectInfo",
    "SshgwPublicToken": "SSHToken",
    "WebhooksDelivery": "WebhookDelivery",
    "WebhooksEndpoint": "WebhookEndpoint",
    "WebhooksPublicEndpoint": "WebhookEndpointInfo",
    "PublicOrgSecret": "OrgSecret",
    "PublicContainerRegistry": "ContainerRegistry",
    "PublicTLSCertificate": "TLSCertificate",
    "PublicServiceSummary": "ServiceSummary",
    "PublicOTelSettings": "OTelSettings",
    "PublicMCPServerSpec": "MCPServerInfo",
    "PublicPortRecord": "PublicPort",
}
DICT_METHODS = set(dir(dict)) | {"parse", "to_dict"}
ALIASES = {
    "SandboxDetails": "GetSandboxDetailsResponse",
    "DesktopCDP": "GetDesktopCDPResponse",
    "PreviewToken": "CreatePreviewTokenResponse",
    "SSHAccess": "CreateSSHAccessResponse",
    "SandboxUsage": "DeleteSandboxResponse",
}


def pascal(s: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", " ", s)
    return "".join(w[:1].upper() + w[1:] for w in s.split())


def snake(name: str) -> str:
    s = name.replace("ID", "Id").replace("URL", "Url").replace("CPU", "Cpu").replace("MB", "Mb").replace("TLS", "Tls")
    s = re.sub(r"(?<=[a-z0-9])([A-Z])", r"_\1", s)
    s = re.sub(r"[^A-Za-z0-9_]", "_", s).lower()
    if s[:1].isdigit():
        s = "f_" + s
    if keyword.iskeyword(s) or s in DICT_METHODS:
        s += "_"
    return s


def doc(text: str, limit: int) -> str:
    """A safe one-line docstring body (no closing-quote or backslash surprises)."""
    text = (text or "").strip()
    if not text:
        return ""
    t = text.splitlines()[0][:limit]
    t = t.replace("\\", "\\\\").replace('"""', "'''")
    if t.endswith('"'):
        t += " "
    return t


class Gen:
    def __init__(self, spec: Dict[str, Any]) -> None:
        self.spec = spec
        self.comps = spec["components"]["schemas"]
        self.classes: Dict[str, List[str]] = {}
        self.order: List[str] = []

    def comp_name(self, ref: str) -> Optional[str]:
        name = ref.rsplit("/", 1)[-1]
        if name in SKIP or name.endswith("Request") or name.endswith("Input"):
            return None
        return RENAME.get(name, name)

    def deref(self, sch: Dict[str, Any]) -> Dict[str, Any]:
        if "$ref" in sch:
            return self.comps[sch["$ref"].rsplit("/", 1)[-1]]
        return sch

    def unwrap_nullable(self, sch: Dict[str, Any]) -> Dict[str, Any]:
        for key in ("anyOf", "oneOf"):
            if key in sch:
                opts = [o for o in sch[key] if o.get("type") != "null"]
                if len(opts) == 1:
                    return opts[0]
        return sch

    def pytype(self, sch: Dict[str, Any], owner: str, field: str) -> Tuple[str, Optional[str], bool]:
        """Return (annotation, model name or None, is_list)."""
        sch = self.unwrap_nullable(sch)
        if "$ref" in sch:
            name = self.comp_name(sch["$ref"])
            if name:
                self.ensure_component(sch["$ref"])
                return f'"{name}"', name, False
            return "Dict[str, Any]", None, False
        t = sch.get("type")
        if isinstance(t, list):
            t = next((x for x in t if x != "null"), None)
        if t == "string":
            return "str", None, False
        if t == "integer":
            return "int", None, False
        if t == "number":
            return "float", None, False
        if t == "boolean":
            return "bool", None, False
        if t == "array":
            inner, model, _ = self.pytype(sch.get("items") or {}, owner, field)
            if model:
                return f'List["{model}"]', model, True
            return f"List[{inner}]", None, False
        if t == "object" or "properties" in sch:
            if sch.get("properties"):
                name = owner + pascal(field)
                self.emit(name, sch)
                return f'"{name}"', name, False
            ap = sch.get("additionalProperties")
            if isinstance(ap, dict) and ap:
                inner, _, _ = self.pytype(ap, owner, field + "Value")
                return f"Dict[str, {inner}]", None, False
            return "Dict[str, Any]", None, False
        return "Any", None, False

    def ensure_component(self, ref: str) -> None:
        raw = ref.rsplit("/", 1)[-1]
        name = self.comp_name(ref)
        if name and name not in self.classes:
            self.emit(name, self.comps[raw])

    def emit(self, name: str, sch: Dict[str, Any]) -> None:
        if name in self.classes:
            return
        self.classes[name] = []  # reserve to break recursion
        props = sch.get("properties") or {}
        lines = ["@register", f"class {name}(Model):"]
        desc = doc(sch.get("description") or "", 300)
        if desc:
            lines.append(f'    """{desc}"""')
        fields: List[Tuple[str, str, Optional[str], bool]] = []
        used = set()
        body: List[str] = []
        for key, p in props.items():
            ann, model, is_list = self.pytype(p, name, key)
            attr = snake(key)
            while attr in used:
                attr += "_"
            used.add(attr)
            fields.append((key, attr, model, is_list))
            pdoc = doc(self.unwrap_nullable(p).get("description") or p.get("description") or "", 200)
            body.append("    @property")
            body.append(f"    def {attr}(self) -> Optional[{ann}]:")
            if pdoc:
                body.append(f'        """{pdoc}"""')
            m = f'"{model}"' if model else "None"
            body.append(f"        return self._get({key!r}, {m}, {is_list})")
            body.append("")
        fmap = ", ".join(f"{k!r}: ({a!r}, {repr(m)}, {lst})" for k, a, m, lst in fields)
        lines.append(f"    _fields = {{{fmap}}}")
        lines.append("")
        lines.extend(body)
        if not props:
            lines.append("    pass")
        self.classes[name] = lines
        self.order.append(name)

    def routes(self) -> List[Tuple[str, str, str, bool]]:
        out = []
        for path, item in sorted(self.spec["paths"].items()):
            for method, op in item.items():
                if method.lower() not in ("get", "post", "put", "patch", "delete"):
                    continue
                for st, resp in sorted(op.get("responses", {}).items()):
                    if not st.startswith("2"):
                        continue
                    sch = ((resp.get("content") or {}).get("application/json") or {}).get("schema")
                    if not sch:
                        continue
                    sch = self.unwrap_nullable(sch)
                    opname = pascal(op.get("operationId") or f"{method} {path}") + "Response"
                    if "$ref" in sch:
                        name = self.comp_name(sch["$ref"])
                        if name:
                            self.ensure_component(sch["$ref"])
                            out.append((method.upper(), path, name, False))
                    elif sch.get("type") == "array" and "$ref" in (sch.get("items") or {}):
                        name = self.comp_name(sch["items"]["$ref"])
                        if name:
                            self.ensure_component(sch["items"]["$ref"])
                            out.append((method.upper(), path, name, True))
                    elif sch.get("properties"):
                        self.emit(opname, sch)
                        out.append((method.upper(), path, opname, False))
                    break
        return out


def main() -> None:
    spec = json.loads(SPEC.read_text())
    g = Gen(spec)
    for raw in sorted(g.comps):
        g.ensure_component(f"#/components/schemas/{raw}")
    routes = g.routes()
    out = [
        '"""Typed API results, generated from the OpenAPI spec by ``scripts/generate_models.py``. Do not edit.',
        "",
        "Every class is a ``dict`` with typed properties: ``info.sandbox_id`` and ``info[\"sandbox_id\"]``",
        "both work, and fields added to the API later stay available through the mapping interface.",
        '"""',
        "",
        "# fmt: off",
        "# ruff: noqa: E501",
        "from __future__ import annotations",
        "",
        "from typing import Any, Dict, List, Optional",
        "",
        "from ._model import Model, add_routes, register",
        "",
        "",
    ]
    for name in g.order:
        out.extend(g.classes[name])
        out.append("")
        out.append("")
    out.append("# Friendlier names for the most used results.")
    for alias, target in ALIASES.items():
        if target in g.classes:
            out.append(f"{alias} = {target}")
    out.append("")
    out.append("")
    out.append("ROUTES = [")
    for m, p, name, is_list in routes:
        out.append(f"    ({m!r}, {p!r}, {name!r}, {is_list}),")
    out.append("]")
    out.append("add_routes(ROUTES)")
    out.append("")
    out.append("__all__ = [")
    for name in sorted(list(g.order) + [a for a, t in ALIASES.items() if t in g.classes]):
        out.append(f"    {name!r},")
    out.append("]")
    OUT.write_text("\n".join(out) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(g.order)} models, {len(routes)} typed routes")


if __name__ == "__main__":
    main()
