"""Result types built by the SDK (command and code results, files, events)."""

from __future__ import annotations

import base64
import json as _json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union


@dataclass
class ExecResult:
    """Result of `Sandbox.run()`: ``stdout``, ``stderr``, ``exit_code``, plus ``ok`` and ``output``."""

    stdout: str
    stderr: str
    exit_code: int
    timed_out: bool = False
    pid: Optional[int] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @property
    def ok(self) -> bool:
        return self.exit_code == 0 and not self.timed_out

    @property
    def output(self) -> str:
        """stdout and stderr together, as you would see them in a terminal."""
        if self.stdout and self.stderr:
            return f"{self.stdout}\n{self.stderr}"
        return self.stdout or self.stderr

    def raise_for_status(self) -> "ExecResult":
        if not self.ok:
            from ._errors import CommandError, CommandTimeoutError

            cls = CommandTimeoutError if self.timed_out else CommandError
            why = "timed out" if self.timed_out else f"exited with code {self.exit_code}"
            raise cls(
                f"sandbox command {why}: {(self.stderr or self.stdout).strip()[-400:]}",
                exit_code=self.exit_code,
                stdout=self.stdout,
                stderr=self.stderr,
                timed_out=self.timed_out,
                status=self.exit_code,
                reason="command_timeout" if self.timed_out else "command_failed",
                body=self.raw,
            )
        return self

    def __getitem__(self, key: str) -> Any:
        if key in self.raw:
            return self.raw[key]
        return getattr(self, key)

    @classmethod
    def from_response(cls, raw: Dict[str, Any]) -> "ExecResult":
        return cls(
            stdout=str(raw.get("stdout") or ""),
            stderr=str(raw.get("stderr") or ""),
            exit_code=int(raw.get("exit_code") or 0),
            timed_out=bool(raw.get("timed_out", False)),
            pid=raw.get("pid"),
            raw=raw,
        )


@dataclass
class OutputEvent:
    """A chunk of live output from a command: ``type`` is ``"stdout"`` or ``"stderr"``."""

    type: str
    data: str
    seq: int = 0


_BINARY_TYPES = {"image/png", "image/jpeg", "application/pdf"}


@dataclass
class ChartElement:
    """One series or slice of a `Chart`.

    line/scatter: ``label`` and ``points`` (``[(x, y), ...]``); bar: ``label`` (category),
    ``group`` (series) and ``value``; pie: ``label``, ``angle`` (degrees) and ``radius``.
    In a ``composite`` chart ``type`` says which kind the element is.
    """

    label: Any = ""
    points: List[List[Any]] = field(default_factory=list)
    group: str = ""
    value: Optional[float] = None
    angle: Optional[float] = None
    radius: Optional[float] = None
    type: Optional[str] = None
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @property
    def x(self) -> List[Any]:
        return [p[0] for p in self.points]

    @property
    def y(self) -> List[Any]:
        return [p[1] for p in self.points]

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "ChartElement":
        return cls(
            label=d.get("label", ""),
            points=[list(p) for p in d.get("points") or []],
            group=str(d.get("group") or ""),
            value=d.get("value"),
            angle=d.get("angle"),
            radius=d.get("radius"),
            type=d.get("type"),
            raw=d,
        )


@dataclass
class Chart:
    """Data behind a matplotlib figure returned by `run_code()` (Python), next to its PNG.

    ``type`` is ``line``, ``scatter``, ``bar``, ``pie``, ``composite`` (several kinds on one
    axes) or ``superchart`` (one `Chart` per subplot in ``elements``/``charts``).

    Example:
        res = sbx.run_code("import matplotlib.pyplot as plt; plt.plot([1, 2], [3, 4]); plt.show()")
        chart = res.chart
        print(chart.type, chart.elements[0].points)
    """

    type: str
    title: Optional[str] = None
    elements: List[Union[ChartElement, "Chart"]] = field(default_factory=list)
    x_label: Optional[str] = None
    y_label: Optional[str] = None
    x_unit: Optional[str] = None
    y_unit: Optional[str] = None
    x_scale: Optional[str] = None
    y_scale: Optional[str] = None
    x_ticks: List[Any] = field(default_factory=list)
    x_tick_labels: List[str] = field(default_factory=list)
    y_ticks: List[Any] = field(default_factory=list)
    y_tick_labels: List[str] = field(default_factory=list)
    orientation: str = "vertical"
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @property
    def charts(self) -> List["Chart"]:
        """Subplot charts of a ``superchart`` (empty for other types)."""
        return [e for e in self.elements if isinstance(e, Chart)]

    def __getitem__(self, key: str) -> Any:
        if key in self.raw:
            return self.raw[key]
        return getattr(self, key)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Chart":
        kind = str(d.get("type") or "unknown")
        els: List[Union[ChartElement, Chart]] = [
            Chart.from_dict(e) if kind == "superchart" else ChartElement.from_dict(e)
            for e in d.get("elements") or []
            if isinstance(e, dict)
        ]
        return cls(
            type=kind,
            title=d.get("title"),
            elements=els,
            x_label=d.get("x_label"),
            y_label=d.get("y_label"),
            x_unit=d.get("x_unit"),
            y_unit=d.get("y_unit"),
            x_scale=d.get("x_scale"),
            y_scale=d.get("y_scale"),
            x_ticks=list(d.get("x_ticks") or []),
            x_tick_labels=list(d.get("x_tick_labels") or []),
            y_ticks=list(d.get("y_ticks") or []),
            y_tick_labels=list(d.get("y_tick_labels") or []),
            orientation=str(d.get("orientation") or "vertical"),
            raw=d,
        )


@dataclass
class RichResult:
    """One rich output of `run_code()` (a chart, table, HTML, JSON, ...).

    ``type`` is a MIME type; ``data`` is text, or base64 for binary types. Use the typed
    accessors (``png``, ``html``, ``json``, ...) or ``save(path)``. Matplotlib figures also
    carry their data as a `Chart` in ``chart``.
    """

    type: str
    data: Any
    is_main_result: bool = False
    chart: Optional[Chart] = None

    def _text(self, mime: str) -> Optional[str]:
        return str(self.data) if self.type == mime else None

    @property
    def text(self) -> Optional[str]:
        return self._text("text/plain")

    @property
    def html(self) -> Optional[str]:
        return self._text("text/html")

    @property
    def markdown(self) -> Optional[str]:
        return self._text("text/markdown")

    @property
    def svg(self) -> Optional[str]:
        return self._text("image/svg+xml")

    @property
    def latex(self) -> Optional[str]:
        return self._text("text/latex")

    @property
    def javascript(self) -> Optional[str]:
        return self._text("application/javascript")

    @property
    def json(self) -> Any:
        if self.type != "application/json":
            return None
        if isinstance(self.data, str):
            try:
                return _json.loads(self.data)
            except ValueError:
                return self.data
        return self.data

    def _bytes(self, mime: str) -> Optional[bytes]:
        if self.type != mime:
            return None
        if isinstance(self.data, bytes):
            return self.data
        return base64.b64decode(self.data)

    @property
    def png(self) -> Optional[bytes]:
        return self._bytes("image/png")

    @property
    def jpeg(self) -> Optional[bytes]:
        return self._bytes("image/jpeg")

    @property
    def pdf(self) -> Optional[bytes]:
        return self._bytes("application/pdf")

    @property
    def is_image(self) -> bool:
        return self.type.startswith("image/")

    def to_bytes(self) -> bytes:
        if self.type in _BINARY_TYPES:
            return base64.b64decode(self.data) if not isinstance(self.data, bytes) else self.data
        if isinstance(self.data, (dict, list)):
            return _json.dumps(self.data).encode()
        return str(self.data).encode()

    def __getitem__(self, key: str) -> Any:
        """Dict-style access (``item["type"]``, ``item["data"]``) for code written against raw responses."""
        return getattr(self, key)

    def save(self, path: str) -> str:
        """Write this output to a local file (PNG bytes, SVG/HTML text, ...) and return the path."""
        with open(path, "wb") as f:
            f.write(self.to_bytes())
        return path

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "RichResult":
        chart = d.get("chart")
        return cls(
            type=str(d.get("type") or "text/plain"),
            data=d.get("data"),
            is_main_result=bool(d.get("is_main_result", False)),
            chart=Chart.from_dict(chart) if isinstance(chart, dict) else None,
        )


@dataclass
class CodeResult:
    """Result of `Sandbox.run_code()`.

    ``stdout``/``stderr`` are what the code printed, ``result`` is the value of the last
    expression (as text, like a notebook cell), ``error`` is the traceback if it raised, and
    ``results`` holds rich outputs such as charts (`RichResult`).
    """

    stdout: str
    stderr: str
    result: Optional[str]
    error: Optional[str]
    results: List[RichResult] = field(default_factory=list)
    language: str = "python"
    context_id: str = "default"
    duration_ms: int = 0
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @property
    def ok(self) -> bool:
        return not self.error

    @property
    def text(self) -> str:
        """Printed output, or the last expression's value when nothing was printed."""
        return self.stdout if self.stdout else (self.result or "")

    @property
    def images(self) -> List[RichResult]:
        return [r for r in self.results if r.is_image]

    @property
    def png(self) -> Optional[bytes]:
        """The first PNG output (e.g. a matplotlib chart), if any."""
        for r in self.results:
            if r.type == "image/png":
                return r.png
        return None

    @property
    def charts(self) -> List[Chart]:
        """Structured data of every matplotlib figure the code produced."""
        return [r.chart for r in self.results if r.chart is not None]

    @property
    def chart(self) -> Optional[Chart]:
        """The first figure's `Chart`, if any."""
        charts = self.charts
        return charts[0] if charts else None

    def raise_for_status(self) -> "CodeResult":
        if self.error:
            from ._errors import CodeExecutionError

            last = self.error.strip().splitlines()[-1] if self.error.strip() else "error"
            raise CodeExecutionError(f"code raised: {last}", reason="code_error", body=self.raw)
        return self

    def __getitem__(self, key: str) -> Any:
        """Dict-style access to the raw response, e.g. ``res["results"]``."""
        if key in self.raw:
            return self.raw[key]
        return getattr(self, key)

    @classmethod
    def from_response(cls, raw: Dict[str, Any]) -> "CodeResult":
        res = raw.get("result")
        return cls(
            stdout=str(raw.get("stdout") or ""),
            stderr=str(raw.get("stderr") or ""),
            result=None if res is None else str(res),
            error=raw.get("error") or None,
            results=[RichResult.from_dict(r) for r in (raw.get("results") or []) if isinstance(r, dict)],
            language=str(raw.get("language") or "python"),
            context_id=str(raw.get("context_id") or "default"),
            duration_ms=int(raw.get("duration_ms") or 0),
            raw=raw,
        )


@dataclass
class FileInfo:
    """A file or directory inside a sandbox (`fs.list()`, `fs.stat()`)."""

    name: str
    path: str
    is_dir: bool
    size: int
    mode: str
    mod_time: str
    owner: str = ""
    group: str = ""
    is_symlink: bool = False

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "FileInfo":
        return cls(
            name=str(d.get("name", "")),
            path=str(d.get("path", "")),
            is_dir=bool(d.get("is_dir", False)),
            size=int(d.get("size", 0) or 0),
            mode=str(d.get("mode", "")),
            mod_time=str(d.get("mod_time", "")),
            owner=str(d.get("owner", "")),
            group=str(d.get("group", "")),
            is_symlink=bool(d.get("is_symlink", False)),
        )


@dataclass
class SearchMatch:
    """A line that matched `fs.search()`."""

    path: str
    line: int
    text: str


@dataclass
class ReplaceResult:
    """Outcome of `fs.replace()`: the files changed and the total number of replacements."""

    files: List[str]
    replacements: int


@dataclass
class WriteResult:
    """Outcome of a file upload: the remote ``path`` and how many ``bytes`` were written."""

    path: str
    bytes: int


@dataclass
class WatchEvent:
    """A filesystem change seen by `fs.watch()`: ``type`` is create, write, remove, rename or chmod."""

    type: str
    path: str


@dataclass
class ProcessInfo:
    """A background process started with ``run(..., background=True)``."""

    pid: int
    command: str = ""
    tag: str = ""
    running: bool = True
    exit_code: Optional[int] = None
    timed_out: bool = False
    error: Optional[str] = None
    started_at: str = ""
    ended_at: Optional[str] = None
    stdout_bytes: int = 0
    stderr_bytes: int = 0
    truncated: bool = False

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "ProcessInfo":
        return cls(
            pid=int(d.get("pid") or 0),
            command=str(d.get("command") or ""),
            tag=str(d.get("tag") or ""),
            running=bool(d.get("running", False)),
            exit_code=d.get("exit_code"),
            timed_out=bool(d.get("timed_out", False)),
            error=d.get("error"),
            started_at=str(d.get("started_at") or ""),
            ended_at=d.get("ended_at"),
            stdout_bytes=int(d.get("stdout_bytes") or 0),
            stderr_bytes=int(d.get("stderr_bytes") or 0),
            truncated=bool(d.get("truncated", False)),
        )


@dataclass
class BuildLogEvent:
    """A line of image build output, or the final status (``type == "done"``)."""

    type: str
    line: str = ""
    status: str = ""
    template_id: str = ""
    error: str = ""


# ---- Language server (LSP) results ------------------------------------------------------

_COMPLETION_KINDS = [
    "",
    "text",
    "method",
    "function",
    "constructor",
    "field",
    "variable",
    "class",
    "interface",
    "module",
    "property",
    "unit",
    "value",
    "enum",
    "keyword",
    "snippet",
    "color",
    "file",
    "reference",
    "folder",
    "enum_member",
    "constant",
    "struct",
    "event",
    "operator",
    "type_parameter",
]
_SYMBOL_KINDS = [
    "",
    "file",
    "module",
    "namespace",
    "package",
    "class",
    "method",
    "property",
    "field",
    "constructor",
    "enum",
    "interface",
    "function",
    "variable",
    "constant",
    "string",
    "number",
    "boolean",
    "array",
    "object",
    "key",
    "null",
    "enum_member",
    "struct",
    "event",
    "operator",
    "type_parameter",
]


def _kind(names: List[str], k: Any) -> str:
    return names[k] if isinstance(k, int) and 0 < k < len(names) else ""


def uri_to_path(uri: str) -> str:
    from urllib.parse import unquote, urlparse

    return unquote(urlparse(uri).path) if uri.startswith("file://") else uri


@dataclass
class Position:
    """A zero-based line and character offset in a file (LSP ``Position``)."""

    line: int
    character: int

    def to_dict(self) -> Dict[str, int]:
        return {"line": self.line, "character": self.character}

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Position":
        return cls(line=int(d.get("line") or 0), character=int(d.get("character") or 0))


@dataclass
class Range:
    start: Position
    end: Position

    @classmethod
    def from_dict(cls, d: Optional[Dict[str, Any]]) -> "Range":
        d = d or {}
        return cls(start=Position.from_dict(d.get("start") or {}), end=Position.from_dict(d.get("end") or {}))


@dataclass
class Location:
    """A range in a file; ``path`` is the sandbox path of ``uri``."""

    uri: str
    range: Range

    @property
    def path(self) -> str:
        return uri_to_path(self.uri)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Location":
        # LocationLink uses targetUri/targetSelectionRange
        uri = str(d.get("uri") or d.get("targetUri") or "")
        rng = d.get("range") or d.get("targetSelectionRange") or d.get("targetRange")
        return cls(uri=uri, range=Range.from_dict(rng))


@dataclass
class CompletionItem:
    """One completion suggestion; ``kind`` is a name such as ``function`` or ``variable``."""

    label: str
    kind: str = ""
    detail: str = ""
    documentation: str = ""
    insert_text: str = ""
    sort_text: str = ""
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "CompletionItem":
        doc = d.get("documentation") or ""
        if isinstance(doc, dict):
            doc = doc.get("value") or ""
        edit = d.get("textEdit") or {}
        return cls(
            label=str(d.get("label") or ""),
            kind=_kind(_COMPLETION_KINDS, d.get("kind")),
            detail=str(d.get("detail") or ""),
            documentation=str(doc),
            insert_text=str(d.get("insertText") or edit.get("newText") or d.get("label") or ""),
            sort_text=str(d.get("sortText") or ""),
            raw=d,
        )


@dataclass
class CompletionList:
    """Completions at a position; iterate it or read ``items``."""

    items: List[CompletionItem] = field(default_factory=list)
    is_incomplete: bool = False

    def __iter__(self) -> Any:
        return iter(self.items)

    def __len__(self) -> int:
        return len(self.items)

    @property
    def labels(self) -> List[str]:
        return [i.label for i in self.items]

    @classmethod
    def from_result(cls, res: Any) -> "CompletionList":
        if isinstance(res, list):
            return cls(items=[CompletionItem.from_dict(i) for i in res if isinstance(i, dict)])
        if isinstance(res, dict):
            return cls(
                items=[CompletionItem.from_dict(i) for i in res.get("items") or [] if isinstance(i, dict)],
                is_incomplete=bool(res.get("isIncomplete", False)),
            )
        return cls()


@dataclass
class LspSymbol:
    """A symbol (class, function, variable, ...) in a file or the project."""

    name: str
    kind: str
    location: Location
    container_name: str = ""
    detail: str = ""
    children: List["LspSymbol"] = field(default_factory=list)
    raw: Dict[str, Any] = field(default_factory=dict, repr=False)

    @property
    def path(self) -> str:
        return self.location.path

    @property
    def line(self) -> int:
        return self.location.range.start.line

    @classmethod
    def from_dict(cls, d: Dict[str, Any], uri: str = "") -> "LspSymbol":
        if "location" in d:  # SymbolInformation / WorkspaceSymbol
            loc_d = d.get("location") or {}
            loc = Location.from_dict(loc_d) if "range" in loc_d else Location(uri=str(loc_d.get("uri") or uri), range=Range.from_dict(None))
        else:  # DocumentSymbol (hierarchical)
            loc = Location(uri=uri, range=Range.from_dict(d.get("selectionRange") or d.get("range")))
        return cls(
            name=str(d.get("name") or ""),
            kind=_kind(_SYMBOL_KINDS, d.get("kind")),
            location=loc,
            container_name=str(d.get("containerName") or ""),
            detail=str(d.get("detail") or ""),
            children=[cls.from_dict(c, uri) for c in d.get("children") or [] if isinstance(c, dict)],
            raw=d,
        )


@dataclass
class Diagnostic:
    """An error, warning or hint the language server reported for a file."""

    path: str
    range: Range
    message: str
    severity: str = "error"
    source: str = ""
    code: Any = None

    @classmethod
    def from_dict(cls, d: Dict[str, Any], uri: str) -> "Diagnostic":
        sev = {1: "error", 2: "warning", 3: "information", 4: "hint"}.get(d.get("severity") or 1, "error")
        return cls(
            path=uri_to_path(uri),
            range=Range.from_dict(d.get("range")),
            message=str(d.get("message") or ""),
            severity=sev,
            source=str(d.get("source") or ""),
            code=d.get("code"),
        )


@dataclass
class Hover:
    """Hover text (types, signatures, docs) at a position."""

    contents: str
    range: Optional[Range] = None

    @property
    def text(self) -> str:
        """``contents`` without markdown code fences."""
        return "\n".join(line for line in self.contents.splitlines() if not line.startswith("```")).strip()

    @classmethod
    def from_result(cls, res: Any) -> Optional["Hover"]:
        if not isinstance(res, dict):
            return None
        c = res.get("contents")
        parts = c if isinstance(c, list) else [c]
        text = "\n\n".join(str(p.get("value") if isinstance(p, dict) else p) for p in parts if p)
        return cls(contents=text, range=Range.from_dict(res["range"]) if res.get("range") else None)
