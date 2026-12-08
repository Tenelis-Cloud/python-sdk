# This file is generated from tenelis/_async by scripts/unasync.py. Do not edit.
"""Language servers (LSP) inside a sandbox: completions, symbols, hover, definitions, diagnostics."""

from __future__ import annotations

import json
import posixpath
import time
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union
from urllib.parse import quote

from .._sync_helpers import new_lock, ws_recv
from .._errors import TenelisError
from .._results import (
    CompletionList,
    Diagnostic,
    Hover,
    Location,
    LspSymbol,
    Position,
)
from .._ws import WebSocketClosed

if TYPE_CHECKING:
    from .sandbox import Sandbox

_LANGUAGE_IDS = {
    ".py": "python",
    ".pyi": "python",
    ".ts": "typescript",
    ".mts": "typescript",
    ".cts": "typescript",
    ".tsx": "typescriptreact",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".jsx": "javascriptreact",
}

PositionLike = Union[Position, "tuple[int, int]", Dict[str, int]]


def _position(pos: PositionLike, character: Optional[int] = None) -> Dict[str, int]:
    if isinstance(pos, int):
        return {"line": pos, "character": int(character or 0)}
    if isinstance(pos, Position):
        return pos.to_dict()
    if isinstance(pos, dict):
        return {"line": int(pos.get("line", 0)), "character": int(pos.get("character", 0))}
    line, char = pos
    return {"line": int(line), "character": int(char)}


class LspServer:
    """A language server running inside the sandbox, rooted at ``project_path``.

    ``language`` is ``python`` (pylsp), ``typescript`` or ``javascript``
    (typescript-language-server); pass ``command`` to run any other stdio language server
    (``gopls``, ``rust-analyzer``, ...). Positions are zero-based ``(line, character)``.

    Example:
        with sandbox.create_lsp_server("python", "/workspace/app") as lsp:
            items = lsp.completions("main.py", 3, 7)
            print([i.label for i in items])
            print(lsp.document_symbols("main.py"))
    """

    def __init__(
        self,
        sandbox: "Sandbox",
        language: str,
        project_path: str = "/workspace",
        *,
        command: Optional[str] = None,
        request_timeout: float = 60.0,
        settings: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._sbx = sandbox
        self.language = language
        self.project_path = project_path.rstrip("/") or "/"
        self.command = command
        self.request_timeout = request_timeout
        self.settings = settings or {}
        self.capabilities: Dict[str, Any] = {}
        self._ws: Any = None
        self._lock = new_lock()
        self._next_id = 0
        self._responses: Dict[int, Dict[str, Any]] = {}
        self._versions: Dict[str, int] = {}
        self._diagnostics: Dict[str, List[Diagnostic]] = {}
        self._fresh_diagnostics: set = set()

    # ---- lifecycle ------------------------------------------------------------------------

    @property
    def is_running(self) -> bool:
        return self._ws is not None

    def start(self) -> "LspServer":
        """Start the server and run the LSP ``initialize`` handshake."""
        if self._ws is not None:
            return self
        params: Dict[str, Any] = {"language": self.language, "root": self.project_path}
        if self.command:
            params["command"] = self.command
        self._ws = self._sbx._t.websocket(f"/v1/sandboxes/{self._sbx.sandbox_id}/lsp", params=params)
        root_uri = self._uri(self.project_path)
        result = self.request(
            "initialize",
            {
                "processId": None,
                "clientInfo": {"name": "tenelis-python"},
                "rootUri": root_uri,
                "rootPath": self.project_path,
                "workspaceFolders": [{"uri": root_uri, "name": posixpath.basename(self.project_path) or "workspace"}],
                "initializationOptions": self.settings or None,
                "capabilities": {
                    "textDocument": {
                        "synchronization": {"didSave": False, "dynamicRegistration": False},
                        "completion": {
                            "completionItem": {"snippetSupport": False, "documentationFormat": ["markdown", "plaintext"]},
                            "contextSupport": True,
                        },
                        "hover": {"contentFormat": ["markdown", "plaintext"]},
                        "definition": {"linkSupport": True},
                        "references": {},
                        "documentSymbol": {"hierarchicalDocumentSymbolSupport": True},
                        "publishDiagnostics": {"relatedInformation": False},
                    },
                    "workspace": {"symbol": {}, "configuration": True, "workspaceFolders": True},
                },
            },
        )
        self.capabilities = (result or {}).get("capabilities") or {}
        self.notify("initialized", {})
        return self

    def stop(self) -> None:
        """Shut the server down and close the connection."""
        if self._ws is None:
            return
        try:
            self.request("shutdown", None, timeout=10)
            self.notify("exit", None)
        except Exception:
            pass
        try:
            self._ws.close()
        except Exception:
            pass
        self._ws = None

    def __enter__(self) -> "LspServer":
        return self.start()

    def __exit__(self, *exc: Any) -> None:
        self.stop()

    # ---- documents ------------------------------------------------------------------------

    def did_open(self, path: str, text: Optional[str] = None, *, language_id: Optional[str] = None) -> None:
        """Tell the server a file is open. Reads it from the sandbox unless ``text`` is given."""
        full = self._abs(path)
        if text is None:
            text = self._sbx.fs.read_text(full)
        self._versions[full] = 1
        lang = language_id or _LANGUAGE_IDS.get(posixpath.splitext(full)[1], self.language)
        self.notify("textDocument/didOpen", {"textDocument": {"uri": self._uri(full), "languageId": lang, "version": 1, "text": text}})

    def did_change(self, path: str, text: str) -> None:
        """Replace an open file's contents (the server sees unsaved edits)."""
        full = self._abs(path)
        if full not in self._versions:
            self.did_open(full, text)
            return
        self._versions[full] += 1
        self.notify(
            "textDocument/didChange",
            {"textDocument": {"uri": self._uri(full), "version": self._versions[full]}, "contentChanges": [{"text": text}]},
        )

    def did_close(self, path: str) -> None:
        full = self._abs(path)
        if self._versions.pop(full, None) is not None:
            self.notify("textDocument/didClose", {"textDocument": {"uri": self._uri(full)}})

    # ---- queries --------------------------------------------------------------------------

    def completions(self, path: str, line: Union[int, PositionLike], character: Optional[int] = None) -> CompletionList:
        """Completion suggestions at a position (opens the file if needed)."""
        res = self._at("textDocument/completion", path, line, character)
        return CompletionList.from_result(res)

    def hover(self, path: str, line: Union[int, PositionLike], character: Optional[int] = None) -> Optional[Hover]:
        """Type/signature/docs at a position, or ``None``."""
        return Hover.from_result(self._at("textDocument/hover", path, line, character))

    def definition(self, path: str, line: Union[int, PositionLike], character: Optional[int] = None) -> List[Location]:
        """Where the symbol at a position is defined."""
        return self._locations(self._at("textDocument/definition", path, line, character))

    def references(
        self, path: str, line: Union[int, PositionLike], character: Optional[int] = None, *, include_declaration: bool = True
    ) -> List[Location]:
        """Every use of the symbol at a position."""
        res = self._at("textDocument/references", path, line, character, {"context": {"includeDeclaration": include_declaration}})
        return self._locations(res)

    def document_symbols(self, path: str) -> List[LspSymbol]:
        """Classes, functions, variables, ... defined in a file (nested in ``children``)."""
        full = self._abs(path)
        self._ensure_open(full)
        res = self.request("textDocument/documentSymbol", {"textDocument": {"uri": self._uri(full)}})
        return [LspSymbol.from_dict(s, self._uri(full)) for s in res or [] if isinstance(s, dict)]

    def workspace_symbols(self, query: str = "") -> List[LspSymbol]:
        """Symbols across the project whose names match ``query``."""
        res = self.request("workspace/symbol", {"query": query})
        return [LspSymbol.from_dict(s) for s in res or [] if isinstance(s, dict)]

    sandbox_symbols = workspace_symbols

    def diagnostics(self, path: Optional[str] = None) -> List[Diagnostic]:
        """Diagnostics received so far, for one file or all files."""
        if path is not None:
            return list(self._diagnostics.get(self._uri(self._abs(path)), []))
        return [d for ds in self._diagnostics.values() for d in ds]

    def wait_for_diagnostics(self, path: str, *, timeout: float = 15.0) -> List[Diagnostic]:
        """Open ``path`` (if needed) and wait for the server's next diagnostics for it."""
        full = self._abs(path)
        uri = self._uri(full)
        self._fresh_diagnostics.discard(uri)
        self._ensure_open(full)
        deadline = time.monotonic() + timeout
        with self._lock:
            while uri not in self._fresh_diagnostics:
                left = deadline - time.monotonic()
                if left <= 0:
                    break
                try:
                    self._read_one(left)
                except TimeoutError:
                    break
        return self.diagnostics(full)

    # ---- raw JSON-RPC ---------------------------------------------------------------------

    def request(self, method: str, params: Any, *, timeout: Optional[float] = None) -> Any:
        """Send a JSON-RPC request and return its ``result`` (raises on an error response)."""
        if self._ws is None:
            raise TenelisError("the language server is not running; call start() first", reason="lsp_not_started")
        with self._lock:
            self._next_id += 1
            rid = self._next_id
            self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
            deadline = time.monotonic() + (timeout or self.request_timeout)
            while rid not in self._responses:
                left = deadline - time.monotonic()
                if left <= 0:
                    raise TenelisError(f"{method}: no response from the language server", reason="lsp_timeout")
                try:
                    self._read_one(left)
                except TimeoutError:
                    continue
            msg = self._responses.pop(rid)
        if msg.get("error"):
            err = msg["error"]
            raise TenelisError(f"{method} failed: {err.get('message')}", reason="lsp_error", body=err)
        return msg.get("result")

    def notify(self, method: str, params: Any) -> None:
        """Send a JSON-RPC notification."""
        if self._ws is None:
            raise TenelisError("the language server is not running; call start() first", reason="lsp_not_started")
        self._send({"jsonrpc": "2.0", "method": method, "params": params})

    # ---- internals ------------------------------------------------------------------------

    def _abs(self, path: str) -> str:
        return posixpath.normpath(path if path.startswith("/") else posixpath.join(self.project_path, path))

    @staticmethod
    def _uri(path: str) -> str:
        return "file://" + quote(path)

    def _ensure_open(self, full: str) -> None:
        if full not in self._versions:
            self.did_open(full)

    def _at(self, method: str, path: str, line: Any, character: Optional[int], extra: Optional[Dict[str, Any]] = None) -> Any:
        full = self._abs(path)
        self._ensure_open(full)
        params: Dict[str, Any] = {"textDocument": {"uri": self._uri(full)}, "position": _position(line, character)}
        if extra:
            params.update(extra)
        return self.request(method, params)

    @staticmethod
    def _locations(res: Any) -> List[Location]:
        items = res if isinstance(res, list) else [res] if isinstance(res, dict) else []
        return [Location.from_dict(i) for i in items if isinstance(i, dict)]

    def _send(self, msg: Dict[str, Any]) -> None:
        self._ws.send(json.dumps(msg))

    def _read_one(self, timeout: float) -> None:
        """Read one message and dispatch it (responses, server requests, diagnostics)."""
        try:
            raw = ws_recv(self._ws, timeout)
        except WebSocketClosed as e:
            self._ws = None
            raise TenelisError(f"language server stopped: {e.reason or 'connection closed'}", reason="lsp_closed") from None
        try:
            msg = json.loads(raw)
        except ValueError:
            return
        if not isinstance(msg, dict):
            return
        method = msg.get("method")
        if method is None and "id" in msg:
            self._responses[msg["id"]] = msg
        elif method is not None and "id" in msg:
            self._send({"jsonrpc": "2.0", "id": msg["id"], "result": self._answer(method, msg.get("params"))})
        elif method == "textDocument/publishDiagnostics":
            p = msg.get("params") or {}
            uri = str(p.get("uri") or "")
            self._diagnostics[uri] = [Diagnostic.from_dict(d, uri) for d in p.get("diagnostics") or [] if isinstance(d, dict)]
            self._fresh_diagnostics.add(uri)

    def _answer(self, method: str, params: Any) -> Any:
        """Replies to requests the server sends the client."""
        if method == "workspace/configuration":
            items = (params or {}).get("items") or []
            return [self.settings.get(i.get("section", ""), None) if self.settings else None for i in items]
        if method == "workspace/workspaceFolders":
            return [{"uri": self._uri(self.project_path), "name": posixpath.basename(self.project_path)}]
        return None
