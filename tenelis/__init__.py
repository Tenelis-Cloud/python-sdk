"""Tenelis Python SDK: Firecracker microVM sandboxes for AI agents.

    from tenelis import Sandbox

    with Sandbox.create() as sandbox:
        print(sandbox.run('echo "Hello from Tenelis!"').stdout)

Async code uses `AsyncSandbox` / `AsyncTenelis` with the same methods:

    async with await AsyncSandbox.create() as sandbox:
        print((await sandbox.run("uname -r")).stdout)

Set ``TENELIS_API_KEY`` (create a key at https://console.tenelis.com). Docs: https://docs.tenelis.com
"""

from . import models
from ._async.client import AsyncSandboxBuilder, AsyncTenelis
from ._async.commands import AsyncCommandHandle, AsyncCommands
from ._async.filesystem import AsyncFilesystem, AsyncWatchHandle
from ._async.lsp import AsyncLspServer
from ._async.pty import AsyncPty, AsyncPtySession
from ._async.sandbox import AsyncSandbox, AsyncSandboxPaginator, set_default_config
from ._async.tools import AsyncCodeInterpreter, AsyncDesktop, AsyncGit, AsyncProcessSessions
from ._config import ClientConfig
from ._errors import (
    AccountSuspendedError,
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    CodeExecutionError,
    CommandError,
    CommandTimeoutError,
    ConflictError,
    InsufficientBalanceError,
    LanguageUnavailableError,
    NameTakenError,
    NotFoundError,
    PathNotFoundError,
    PayloadTooLargeError,
    PaymentRequiredError,
    PermissionDeniedError,
    QuotaExceededError,
    RateLimitError,
    SandboxNotFoundError,
    ServerError,
    ServiceUnavailableError,
    TenelisError,
)
from ._extras import Tenelis
from ._results import (
    BuildLogEvent,
    Chart,
    ChartElement,
    CodeResult,
    CompletionItem,
    CompletionList,
    Diagnostic,
    ExecResult,
    FileInfo,
    Hover,
    Location,
    LspSymbol,
    OutputEvent,
    Position,
    ProcessInfo,
    Range,
    ReplaceResult,
    RichResult,
    SearchMatch,
    WatchEvent,
    WriteResult,
)
from ._sync.client import SandboxBuilder
from ._sync.commands import CommandHandle, Commands
from ._sync.filesystem import Filesystem, WatchHandle
from ._sync.lsp import LspServer
from ._sync.pty import Pty, PtySession
from ._sync.sandbox import Sandbox, SandboxPaginator
from ._sync.tools import CodeInterpreter, Desktop, Git, ProcessSessions
from ._transport_base import __version__
from ._utils import SecretRule, VolumeMount
from .app import (
    CloudBucketMount,
    Cron,
    Dict,
    DurableWorkflow,
    Queue,
    QueueDepthAutoscaler,
    RemoteFunction,
    TaskQueue,
    TenelisApp,
    durable_sleep,
    durable_sleep_until,
    step,
    wait_for_event,
)
from .integrations import (
    TenelisDeepAgentSandbox,
    TenelisToolSpec,
    tenelis_chat_model,
    tenelis_deep_agent,
    tenelis_langchain_tools,
    tenelis_langgraph_tools,
)
from .toolbox import Image

# Names used by earlier releases.
SandboxFS = Filesystem
SandboxDesktop = Desktop
SandboxGit = Git

__all__ = [
    "__version__",
    # Sandboxes (sync and async)
    "Sandbox",
    "AsyncSandbox",
    "Tenelis",
    "AsyncTenelis",
    "SandboxBuilder",
    "AsyncSandboxBuilder",
    "SandboxPaginator",
    "AsyncSandboxPaginator",
    "ClientConfig",
    "set_default_config",
    "Image",
    "SecretRule",
    "VolumeMount",
    "CloudBucketMount",
    # Sandbox parts
    "Filesystem",
    "AsyncFilesystem",
    "WatchHandle",
    "AsyncWatchHandle",
    "Commands",
    "AsyncCommands",
    "CommandHandle",
    "AsyncCommandHandle",
    "Pty",
    "AsyncPty",
    "PtySession",
    "AsyncPtySession",
    "LspServer",
    "AsyncLspServer",
    "CodeInterpreter",
    "AsyncCodeInterpreter",
    "Desktop",
    "AsyncDesktop",
    "Git",
    "AsyncGit",
    "ProcessSessions",
    "AsyncProcessSessions",
    "SandboxFS",
    "SandboxDesktop",
    "SandboxGit",
    # Results
    "ExecResult",
    "CodeResult",
    "RichResult",
    "Chart",
    "ChartElement",
    "CompletionItem",
    "CompletionList",
    "LspSymbol",
    "Diagnostic",
    "Hover",
    "Location",
    "Position",
    "Range",
    "OutputEvent",
    "ProcessInfo",
    "FileInfo",
    "SearchMatch",
    "ReplaceResult",
    "WriteResult",
    "WatchEvent",
    "BuildLogEvent",
    "models",
    # Errors
    "TenelisError",
    "BadRequestError",
    "AuthenticationError",
    "PaymentRequiredError",
    "InsufficientBalanceError",
    "QuotaExceededError",
    "PermissionDeniedError",
    "AccountSuspendedError",
    "NotFoundError",
    "SandboxNotFoundError",
    "PathNotFoundError",
    "ConflictError",
    "NameTakenError",
    "PayloadTooLargeError",
    "RateLimitError",
    "LanguageUnavailableError",
    "ServerError",
    "ServiceUnavailableError",
    "APIConnectionError",
    "APITimeoutError",
    "CommandError",
    "CommandTimeoutError",
    "CodeExecutionError",
    # Serverless apps
    "TenelisApp",
    "RemoteFunction",
    "DurableWorkflow",
    "TaskQueue",
    "QueueDepthAutoscaler",
    "Cron",
    "Queue",
    "Dict",
    "step",
    "durable_sleep",
    "durable_sleep_until",
    "wait_for_event",
    # Admin and integrations
    "TenelisToolSpec",
    "TenelisDeepAgentSandbox",
    "tenelis_chat_model",
    "tenelis_deep_agent",
    "tenelis_langchain_tools",
    "tenelis_langgraph_tools",
]
