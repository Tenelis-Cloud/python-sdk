"""Drop-in LangChain / LangGraph / Deep Agents integrations backed by a shared stateful Tenelis microVM:
  - LangChain & LangGraph (`tenelis_langchain_tools`, `tenelis_langgraph_tools`)
  - LangChain Deep Agents Sandbox Backend (`TenelisDeepAgentSandbox`)
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from .._sync.sandbox import Sandbox

try:
    from deepagents.backends.protocol import (  # type: ignore
        ExecuteResponse as _DAExecuteResponse,
    )
    from deepagents.backends.protocol import (
        FileDownloadResponse as _DAFileDownloadResponse,
    )
    from deepagents.backends.protocol import (
        FileUploadResponse as _DAFileUploadResponse,
    )
    from deepagents.backends.sandbox import BaseSandbox as _DABaseSandbox  # type: ignore

    class _CompatExecuteResponse(_DAExecuteResponse):
        """DeepAgents ExecuteResponse with dict-style lookup for backwards compatibility."""

        def __getitem__(self, key: str) -> Any:
            return getattr(self, key)

    _HAS_DEEPAGENTS = True
except ImportError:
    _DABaseSandbox = object  # type: ignore
    _HAS_DEEPAGENTS = False


@dataclass
class TenelisToolSpec:
    name: str
    description: str
    parameters: Dict[str, Any]
    func: Callable[..., str]

    def __call__(self, *args: Any, **kwargs: Any) -> str:
        return self.func(*args, **kwargs)

    def to_openai_schema(self) -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


def _build_shared_tools(
    *,
    sandbox: Optional[Sandbox] = None,
    template: str = "agent-4g",
    timeout: int = 900,
    allowed_domains: Optional[List[str]] = None,
    include_cdp: bool = False,
    **create_kwargs: Any,
) -> Tuple[Sandbox, List[TenelisToolSpec], Callable[[], Dict[str, Any]]]:
    owns_sbx = sandbox is None
    sbx = sandbox or Sandbox.create(
        template=template,
        timeout=timeout,
        allowed_domains=allowed_domains,
        **create_kwargs,
    )

    def code_interpreter(code: str, context_id: str = "default") -> str:
        """Execute Python code in a persistent stateful interpreter inside the Tenelis microVM."""
        res = sbx.code_interpreter.run_code(code, context_id=context_id)
        return json.dumps(res.raw, default=str)

    def shell(command: str) -> str:
        """Run a bash shell command inside the isolated Tenelis microVM."""
        res = sbx.exec(command)
        return json.dumps(res, default=str)

    def read_file(path: str) -> str:
        """Read a UTF-8 file from the Tenelis microVM filesystem."""
        return sbx.fs.read_text(path)

    def write_file(path: str, content: str) -> str:
        """Write UTF-8 text to a file inside the Tenelis microVM filesystem."""
        res = sbx.fs.write(path, content)
        return json.dumps(res, default=str)

    specs: List[TenelisToolSpec] = [
        TenelisToolSpec(
            name="code_interpreter",
            description="Execute Python code inside a persistent stateful microVM interpreter (preserves variables, imports, and captures charts).",
            parameters={
                "type": "object",
                "required": ["code"],
                "properties": {
                    "code": {"type": "string", "description": "Python code to execute"},
                    "context_id": {"type": "string", "description": "Optional interpreter context ID", "default": "default"},
                },
            },
            func=code_interpreter,
        ),
        TenelisToolSpec(
            name="shell",
            description="Run a bash shell command inside the isolated Firecracker microVM.",
            parameters={
                "type": "object",
                "required": ["command"],
                "properties": {
                    "command": {"type": "string", "description": "Bash command to run"},
                },
            },
            func=shell,
        ),
        TenelisToolSpec(
            name="read_file",
            description="Read a UTF-8 file from the sandbox filesystem.",
            parameters={
                "type": "object",
                "required": ["path"],
                "properties": {"path": {"type": "string"}},
            },
            func=read_file,
        ),
        TenelisToolSpec(
            name="write_file",
            description="Write UTF-8 content to a file inside the sandbox filesystem.",
            parameters={
                "type": "object",
                "required": ["path", "content"],
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                },
            },
            func=write_file,
        ),
    ]

    if include_cdp:
        def browser_cdp(url: str = "about:blank") -> str:
            """Return Chromium Chrome DevTools Protocol (CDP :9222) and live noVNC (:6080) URLs."""
            return json.dumps(sbx.desktop.cdp(url=url), default=str)

        specs.append(
            TenelisToolSpec(
                name="browser_cdp",
                description="Start or inspect Chromium CDP (:9222) and live noVNC (:6080) inside the desktop sandbox.",
                parameters={
                    "type": "object",
                    "properties": {"url": {"type": "string", "default": "about:blank"}},
                },
                func=browser_cdp,
            )
        )

    def close() -> Dict[str, Any]:
        if owns_sbx:
            return sbx.destroy()
        return {"deleted": False, "sandbox_id": sbx.sandbox_id}

    return sbx, specs, close


def tenelis_langchain_tools(**kwargs: Any) -> Tuple[List[Any], Callable[[], Dict[str, Any]]]:
    """Return `(tools, close)` ready for LangChain / LangGraph agents.
    Uses `langchain_core.tools.StructuredTool` when installed, otherwise returns callable `TenelisToolSpec`s.
    """
    _, specs, close = _build_shared_tools(**kwargs)
    try:
        from langchain_core.tools import StructuredTool  # type: ignore

        return [
            StructuredTool.from_function(func=s.func, name=s.name, description=s.description)
            for s in specs
        ], close
    except ImportError:
        return specs, close


class TenelisDeepAgentSandbox(_DABaseSandbox):  # type: ignore[misc]
    """Drop-in LangChain Deep Agents / LangGraph Sandbox Backend powered by Tenelis Firecracker microVMs.

    Subclasses `deepagents.backends.sandbox.BaseSandbox` when `deepagents` is installed,
    providing full native `SandboxBackendProtocol` support (`execute`, `upload_files`,
    `download_files`, `read`, `write`, `edit`, `ls_info`, `grep_raw`, `glob_info`, `delete`).

    Usage:
        from tenelis import TenelisDeepAgentSandbox, tenelis_deep_agent

        agent, backend = tenelis_deep_agent("anthropic:claude-opus-5-5", template="agent-python-4g")
    """

    def __init__(
        self,
        sandbox: Optional[Sandbox] = None,
        *,
        template: str = "agent-4g",
        timeout: int = 900,
        **create_kwargs: Any,
    ) -> None:
        self._owns = sandbox is None
        self.sandbox = sandbox or Sandbox.create(
            template=template,
            timeout=timeout,
            auto_pause=True,
            **create_kwargs,
        )

    @property
    def id(self) -> str:
        return self.sandbox.sandbox_id

    def execute(self, command: str, *, timeout: Optional[int] = None) -> Any:
        """Run a shell command and return `ExecuteResponse(output, exit_code, truncated)`."""
        res = self.sandbox.exec(command, timeout=timeout or 60)
        stdout = res.get("stdout", "") or ""
        stderr = res.get("stderr", "") or ""
        combined = stdout + (("\n" + stderr) if stderr else "")
        exit_code = int(res.get("exit_code", 0))
        if _HAS_DEEPAGENTS:
            return _CompatExecuteResponse(output=combined, exit_code=exit_code, truncated=False)
        return {
            "output": combined,
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": exit_code,
            "truncated": False,
        }

    def upload_files(self, files: List[Tuple[str, bytes]]) -> List[Any]:
        """Upload `(path, content_bytes)` pairs into the Tenelis microVM (DeepAgents protocol)."""
        out: List[Any] = []
        for path, content in files:
            try:
                self.sandbox.fs.write(path, content)
                out.append(_DAFileUploadResponse(path=path, error=None) if _HAS_DEEPAGENTS else {"path": path, "error": None})
            except Exception as exc:
                err = str(exc)
                out.append(_DAFileUploadResponse(path=path, error=err) if _HAS_DEEPAGENTS else {"path": path, "error": err})
        return out

    def download_files(self, paths: List[str]) -> List[Any]:
        """Download files from the Tenelis microVM (DeepAgents protocol)."""
        out: List[Any] = []
        for path in paths:
            try:
                data = self.sandbox.fs.read(path)
                out.append(_DAFileDownloadResponse(path=path, content=data, error=None) if _HAS_DEEPAGENTS else {"path": path, "content": data, "error": None})
            except Exception as exc:
                err = "file_not_found" if "404" in str(exc) else str(exc)
                out.append(_DAFileDownloadResponse(path=path, content=None, error=err) if _HAS_DEEPAGENTS else {"path": path, "content": None, "error": err})
        return out

    def read_file(self, path: str) -> str:
        return self.sandbox.fs.read(path).decode("utf-8", errors="replace")

    def write_file(self, path: str, content: str) -> Dict[str, Any]:
        res = self.sandbox.fs.write(path, content)
        return {"path": res.path, "bytes": res.bytes}

    def edit_file(self, path: str, old_string: str, new_string: str) -> Dict[str, Any]:
        current = self.read_file(path)
        if old_string not in current:
            raise ValueError(f"old_string not found in {path}")
        updated = current.replace(old_string, new_string, 1)
        return self.write_file(path, updated)

    def list_files(self, path: str = "/workspace") -> List[Dict[str, Any]]:
        return [asdict(f) for f in self.sandbox.fs.list(path)]

    def grep(self, pattern: str, path: str = "/workspace") -> Dict[str, Any]:
        matches = [asdict(m) for m in self.sandbox.fs.search(pattern, path=path, regex=True)]
        return {"matches": matches, "count": len(matches)}

    def checkpoint(self, label: str = "") -> Dict[str, Any]:
        return self.sandbox.checkpoint(label=label)

    def rollback(self, checkpoint_id: str) -> Dict[str, Any]:
        return self.sandbox.rollback(checkpoint_id)

    def branch(self, count: int = 1, branch_name: str = "") -> Dict[str, Any]:
        return self.sandbox.branch(count=count, branch_name=branch_name)

    def as_langgraph_tools(self) -> List[Any]:
        tools, _ = tenelis_langchain_tools(sandbox=self.sandbox)
        return tools

    def close(self) -> Dict[str, Any]:
        if self._owns:
            return self.sandbox.destroy()
        return {"deleted": False, "sandbox_id": self.sandbox.sandbox_id}

    def __enter__(self) -> "TenelisDeepAgentSandbox":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()


def tenelis_langgraph_tools(**kwargs: Any) -> Tuple[List[Any], Callable[[], Dict[str, Any]]]:
    """Return `(tools, close)` ready for LangGraph / LangChain Deep Agents."""
    return tenelis_langchain_tools(**kwargs)


def tenelis_chat_model(model: str, **kwargs: Any) -> Any:
    """Initialize any LLM provider model via LangChain's `init_chat_model` (no custom provider code).

    Examples:
        llm = tenelis_chat_model("openai:gpt-6.2-sol")
        llm = tenelis_chat_model("anthropic:claude-opus-5-5")
        llm = tenelis_chat_model("google_genai:gemini-2.5-pro")
        llm = tenelis_chat_model("deepseek:deepseek-chat")
    """
    try:
        from langchain.chat_models import init_chat_model  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "Install LangChain to connect to LLM providers: pip install 'tenelis[langchain]'"
        ) from exc
    return init_chat_model(model, **kwargs)


def tenelis_deep_agent(
    model: Any,
    *,
    sandbox: Optional[Sandbox] = None,
    tools: Optional[List[Any]] = None,
    system_prompt: Optional[str] = None,
    template: str = "agent-4g",
    timeout: int = 900,
    **kwargs: Any,
) -> Tuple[Any, TenelisDeepAgentSandbox]:
    """Create a DeepAgents / LangGraph agent backed by a Tenelis Firecracker microVM.

    Accepts either a model string (e.g. `"anthropic:claude-opus-5-5"`, `"openai:gpt-6.2-sol"`)
    or any LangChain `BaseChatModel`. Uses `deepagents.create_deep_agent` when installed,
    falling back to `langgraph.prebuilt.create_react_agent`.
    """
    backend = TenelisDeepAgentSandbox(sandbox=sandbox, template=template, timeout=timeout)
    chat_model = tenelis_chat_model(model) if isinstance(model, str) else model

    try:
        from deepagents import create_deep_agent  # type: ignore

        agent = create_deep_agent(
            model=chat_model,
            tools=list(tools or []),
            system_prompt=system_prompt,
            backend=backend,
            **kwargs,
        )
        return agent, backend
    except ImportError:
        try:
            from langgraph.prebuilt import create_react_agent  # type: ignore

            all_tools = list(backend.as_langgraph_tools()) + list(tools or [])
            agent = create_react_agent(
                model=chat_model,
                tools=all_tools,
                prompt=system_prompt,
                **kwargs,
            )
            return agent, backend
        except ImportError as exc:
            raise ImportError(
                "Install deepagents or langgraph: pip install 'tenelis[langchain]'"
            ) from exc
