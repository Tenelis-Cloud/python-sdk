# Changelog

## 1.0.0 (2026-12-09)

First release on PyPI as `tenelis`.

- `Sandbox` / `AsyncSandbox` and `Tenelis` / `AsyncTenelis`: sync and async clients with identical methods; the sync client is generated from the async source.
- Pooled HTTP transport with `ClientConfig`: curl_cffi by default (browser TLS and HTTP/2 fingerprint, `impersonate="chrome"`), or `http_backend="standard"` for urllib3 (sync) and aiohttp (async). Both offer timeouts, retries with backoff and `Retry-After`, proxy, extra headers, pool size, debug logging and optional OpenTelemetry spans.
- Commands: `run()` with a real `timeout`, live `on_stdout`/`on_stderr`, `background=True` handles (`wait`, `kill`, `send_stdin`, iterate output) and `sandbox.commands` for process management.
- Interactive terminals: `sandbox.pty.create()`, `PtySession.interact()` and `tenelis-sandbox shell`.
- Files: streaming reads and writes with no size limit, parallel multipart uploads with progress, `upload_file`/`download_file`, `upload_dir`/`download_dir`, `write_many`/`read_many`, `stat`, `chmod`, `find`, literal `search`/`replace`, and `watch`/`watch_dir`.
- Code: `run_code()` in Python, JavaScript, TypeScript and Bash (R and Java where installed) with typed rich results (`RichResult`).
- Desktop: screen size, cursor position, mouse press/release, window listing and focus, `open()`, click helpers.
- Lifecycle: sandbox names with get-or-create, `Sandbox.find()`, `Sandbox.list()`, `Sandbox.kill(id)`, `wait()`, `is_running()`.
- Images: `Tenelis().images.build(image, on_log=...)` and `Sandbox.create(image=..., on_build_log=...)` stream build logs.
- Typed results everywhere: result dataclasses plus generated `tenelis.models` (dict subclasses with typed attributes) for every API response.
- Error hierarchy keyed by HTTP status and gateway reason (`SandboxNotFoundError`, `QuotaExceededError`, `NameTakenError`, ...).
- Language servers: `sandbox.create_lsp_server("python" | "typescript" | "javascript", path)` (or any stdio server via `command=`) with `completions`, `document_symbols`, `workspace_symbols`, `hover`, `definition`, `references` and diagnostics, typed as `CompletionList`, `LspSymbol`, `Location`, `Hover`, `Diagnostic`.
- Chart data: `run_code()` returns the data behind matplotlib figures as `res.chart` / `res.charts` (`Chart`: type, title, axes, units, ticks, series points, bar values, pie slices, subplots).
- Preview helpers: `sandbox.get_host(port)`, `preview_url(port)` and `private_preview_url(port)`.
- `ClientConfig(user_agent=...)` / `TENELIS_USER_AGENT` sets the User-Agent for every request, WebSockets and the CLI included. The default is a desktop Chrome User-Agent; the SDK version is sent in `X-Tenelis-SDK`.
- A refused WebSocket upgrade (terminal, language server) raises the same typed error as HTTP calls, e.g. `LanguageUnavailableError`.
