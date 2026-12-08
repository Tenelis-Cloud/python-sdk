# Tenelis Python SDK

Run code, commands and whole AI agents in **Firecracker microVMs on EU bare metal**. Each sandbox is a full Linux machine with its own kernel that boots in ~100 ms, pauses with its memory intact, and never holds your real API keys.

```bash
pip install tenelis
export TENELIS_API_KEY="tnl_..."   # create a key at https://console.tenelis.com
```

```python
from tenelis import Sandbox

with Sandbox.create() as sandbox:
    result = sandbox.run('echo "Hello from Tenelis!"')
    print(result.stdout)  # Hello from Tenelis!
```

Leaving the `with` block deletes the sandbox. Python 3.10+. Full docs: https://docs.tenelis.com

**Async** — every class has an async twin with the same methods (`AsyncSandbox`, `AsyncTenelis`, ...):

```python
import asyncio
from tenelis import AsyncSandbox

async def main():
    async with await AsyncSandbox.create() as sandbox:
        print((await sandbox.run("uname -r")).stdout)

asyncio.run(main())
```

---

## Run code

`run_code()` runs code in a stateful interpreter: variables and imports survive between calls, like notebook cells. Python by default; also `javascript`, `typescript` and `bash`, plus `r` and `java` in the `code-interpreter` and `playground` templates.

```python
sandbox.run_code("import statistics\nprices = [19.99, 24.50, 22.10]")

res = sandbox.run_code("round(statistics.mean(prices), 2)")
print(res.result)   # 22.2  (value of the last expression)

res = sandbox.run_code("1 / 0")
print(res.ok, res.error.splitlines()[-1])   # False ZeroDivisionError: division by zero

print(sandbox.run_code("[1, 2, 3].map(x => x * 2)", language="javascript").result)

res = sandbox.run_code("import matplotlib.pyplot as plt; plt.bar(['a', 'b'], [3, 5]); plt.title('Sales'); plt.show()")
res.results[0].save("chart.png")     # rich outputs: PNG/SVG/HTML/JSON/markdown (RichResult)
print(res.chart.type, [(e.label, e.value) for e in res.chart.elements])   # bar [('a', 3.0), ('b', 5.0)]
```

`res.chart` (and `res.charts`) is the data behind each matplotlib figure: line points, bar values, pie slices, axis labels and units, so an agent can reason about a chart without reading the image. `Sandbox.create("code-interpreter")` comes with numpy, pandas, matplotlib, R and Java preinstalled.

## Language servers (LSP)

Completions, symbols, hover, definitions and diagnostics from a language server running in the sandbox (`python` and `typescript`/`javascript` are built in; pass `command="gopls"` for others):

```python
with sandbox.create_lsp_server("python", "/workspace/app") as lsp:
    print(lsp.completions("main.py", 10, 7).labels)        # zero-based line, character
    print([s.name for s in lsp.document_symbols("main.py")])
    print(lsp.wait_for_diagnostics("main.py"))
```

## Run commands

```python
res = sandbox.run("pytest -q", cwd="/workspace/app", env={"CI": "1"}, timeout=90)
print(res.exit_code, res.ok, res.output)        # stdout + stderr together

sandbox.run("sleep 30", timeout=2).timed_out    # True: the command was killed
sandbox.run("make build", check=True)           # raises CommandError on a non-zero exit
```

**Live output** — get each chunk as it is printed:

```python
sandbox.run("npm install", on_stdout=lambda s: print(s, end=""), timeout=300)
```

**Background commands** — start a process and control it:

```python
server = sandbox.run("python3 -m http.server 8000", background=True)
for event in server:                  # live output until the process exits
    print(event.type, event.data, end="")
server.kill()                          # or .wait(), .send_stdin("..."), .output()

repl = sandbox.commands.start("python3 -i", stdin=True)
repl.send_stdin("print(6 * 7)\n")
print(sandbox.commands.list())         # [ProcessInfo(pid=..., running=True, ...)]
```

## Interactive terminal (PTY)

```python
with sandbox.pty.create(cols=120, rows=40) as term:
    term.send("htop\n")
    print(term.read_until("Tasks").decode())
    term.interact()          # attach your own terminal (Ctrl+] to detach)
```

From a shell: `tenelis-sandbox shell <sandbox-id>`.

## Files

Transfers stream with no size limit: big files go up as parallel 64 MiB parts with per-part retries, directories and batches as a single tar.gz.

```python
sandbox.fs.write("/workspace/data.csv", "city,temp\nBerlin,21\n")      # str, bytes, file object or iterator
sandbox.fs.read_text("/workspace/data.csv")
sandbox.fs.upload_file("model.bin", "/workspace/model.bin", on_progress=lambda done, total: print(done, total))
sandbox.fs.download_file("/workspace/out/report.pdf", "report.pdf")
for chunk in sandbox.fs.read_stream("/workspace/huge.log"):            # constant memory
    ...

sandbox.fs.upload_dir("./my-project", "/workspace/app")                 # skips .git, node_modules, .venv
sandbox.fs.download_dir("/workspace/app/dist", "./dist")
sandbox.fs.write_many({"/workspace/a.py": "print(1)", "/workspace/b.py": "print(2)"})
sandbox.fs.read_many(["/workspace/a.py", "/workspace/b.py"])            # {path: bytes}

for entry in sandbox.fs.list("/workspace"):                              # FileInfo objects
    print(entry.name, entry.size, entry.is_dir)
sandbox.fs.search("TODO", "/workspace", glob="*.py")                    # [SearchMatch(path, line, text)]
sandbox.fs.replace("v1.2.0", "v1.3.0", "/workspace")                    # literal; regex=True for patterns
sandbox.fs.find("*.ipynb")                                              # paths by name
sandbox.fs.stat("/workspace/data.csv")                                  # FileInfo(mode, owner, size, ...)
sandbox.fs.chmod("/workspace/run.sh", "755")
sandbox.fs.move("/workspace/a.py", "/workspace/src/a.py")
sandbox.fs.remove("/workspace/src", recursive=True)
```

**Watch a directory:**

```python
for event in sandbox.fs.watch("/workspace", recursive=True):    # WatchEvent(type, path)
    print(event.type, event.path)

handle = sandbox.fs.watch_dir("/workspace", lambda e: print(e), recursive=True)   # in the background
handle.stop()
```

## Desktop and browser

The `agent-desktop-4g` template is a Linux desktop with Chromium you can drive and watch.

```python
with Sandbox.create("agent-desktop-4g", desktop_resolution=(1280, 800)) as sandbox:
    d = sandbox.desktop
    d.launch("https://example.com")              # or launch("chromium"), any GUI command
    png = d.screenshot()                          # PNG bytes
    w, h = d.screen_size()
    d.double_click(w // 2, h // 2)
    d.type("hello")
    d.press("ctrl+l")
    print(d.windows(), d.cursor_position())
    print(d.stream_url())                         # signed live-view link
    print(d.cdp().cdp_ws_url)                     # connect Playwright/Puppeteer (connect_over_cdp)
```

## Sandboxes

```python
sandbox = Sandbox.create(
    "agent-4g",                      # template: code-interpreter, node-18 ... node-26, ...; Tenelis().platform.templates() lists them
    name="pr-1234",                  # unique per project; reuse_existing=True returns it if it exists
    timeout=600,                     # idle seconds before it auto-pauses (memory is kept)
    env_vars={"APP_ENV": "dev"},
    metadata={"user": "u_42"},
    cpu_count=4, memory_mb=8192,
)
sandbox.info()                       # SandboxDetails: status, resources, network, cost so far
sandbox.is_running()
sandbox.pause()                      # stops compute billing, keeps memory + disk
sandbox = Sandbox.connect(sandbox.sandbox_id)   # resumes it
sandbox.wait("running")
sandbox.set_timeout(1800)
sandbox.kill()

sandbox.get_host(3000)               # "3000-<id>.tenelis.com" (serve on port 3000 inside)
sandbox.preview_url(3000)            # https:// URL; private_preview_url(3000) signs it for private previews

Sandbox.find("pr-1234")              # by name, or None
Sandbox.list(metadata={"user": "u_42"}, state="running")
Sandbox.kill("sandbox-id")           # without connecting first
```

**Custom images, with live build logs:**

```python
from tenelis import Image

image = Image.base("agent-4g").apt_install("ffmpeg").pip_install("pandas", "matplotlib")
sandbox = Sandbox.create(image=image, on_build_log=lambda e: print(e.line))
```

## Configuration

Everything has an environment-variable default; pass a `ClientConfig` to change it per client or per call.

```python
from tenelis import ClientConfig, Sandbox, Tenelis, set_default_config

config = ClientConfig(
    api_key="tnl_...",            # TENELIS_API_KEY
    request_timeout=30,           # TENELIS_REQUEST_TIMEOUT (seconds, default 60)
    max_retries=5,                # TENELIS_MAX_RETRIES (default 3; 429/502/503/504 + network errors)
    max_connections=200,          # connection pool size (default 100)
    user_agent="my-agent/1.0",    # TENELIS_USER_AGENT (default: desktop Chrome User-Agent)
    http_backend="curl_cffi",     # default: curl with a Chrome TLS/HTTP2 fingerprint; "standard" = urllib3/aiohttp
    proxy="http://proxy.internal:3128",   # default: HTTPS_PROXY / NO_PROXY
    headers={"X-Team": "search"},
    debug=True,                   # TENELIS_DEBUG=1: log every request on the "tenelis" logger
)
sandbox = Sandbox.create(config=config)
tenelis = Tenelis(config=config)          # client object with resource namespaces
set_default_config(config)                # or make it the default everywhere
```

Connections are pooled and reused (urllib3 for sync, aiohttp for async), so repeated calls skip the TLS handshake.

**Telemetry:** with `pip install 'tenelis[otel]'` every API call becomes an OpenTelemetry client span (`tenelis GET /v1/sandboxes/{id}`) under your current trace. Turn it off with `ClientConfig(telemetry=False)`.

## Typed results

Results are typed objects: `ExecResult`, `CodeResult`, `Chart`, `FileInfo`, `ProcessInfo`, `WatchEvent`, `CompletionList`, `LspSymbol`, `Diagnostic`, and generated models (`tenelis.models`) for every API response. Models are also plain `dict`s, so `info.status` and `info["status"]` both work and `json.dumps(info)` just works.

## Errors

Every API error is a `TenelisError` with `.status`, `.reason` (a stable string such as `plan_shape_exceeded`), `.retry_after_seconds` and `.request_id`. Catch the broad class or the specific one:

| Exception | When |
|---|---|
| `AuthenticationError` | 401: the API key is missing, unknown or revoked |
| `PaymentRequiredError` → `InsufficientBalanceError`, `QuotaExceededError` | 402: balance used up / plan limit (CPU, RAM, concurrency) reached |
| `PermissionDeniedError` → `AccountSuspendedError` | 403: missing scope / suspended project |
| `NotFoundError` → `SandboxNotFoundError`, `PathNotFoundError` | 404 |
| `ConflictError` → `NameTakenError` | 409 |
| `RateLimitError` | 429 (retried automatically for safe calls) |
| `LanguageUnavailableError` | `run_code` language not in this template |
| `ServerError` → `ServiceUnavailableError` | 5xx / no capacity |
| `APIConnectionError` → `APITimeoutError` | network problems |
| `CommandError` → `CommandTimeoutError`, `CodeExecutionError` | `check=True` failures |

---

## Common Recipes

### 1. Fluent Sandbox Builder & Zero-Secret Credential Broker

Secrets are held by the OpenBao egress broker and injected on outbound TLS requests — **real API keys never enter the Firecracker VM** and are automatically scrubbed from any response body.

```python
from tenelis import Tenelis

client = Tenelis()

with (
    client.sandbox("agent-4g")
    .timeout(600)
    .allow_domains("api.github.com")
    .with_secret(
        "github",
        domain="api.github.com",
        header="Authorization",
        value="ghp_...",
        prefix="Bearer ",
    )
    .call_budget(50)
    .env(APP_ENV="prod")
    .metadata(team="agents")
    .start()
) as sbx:
    res = sbx.run("curl -sS https://api.github.com/user", check=True)
    print(res.stdout)
```

### 2. Human-in-the-Loop (HITL) Egress Approvals

Pause outbound requests to sensitive domains until a human or policy service approves them:

```python
with (
    client.sandbox("agent-4g")
    .allow_domains("api.stripe.com")
    .with_approval_domains("api.stripe.com")
    .start()
) as sbx:
    # From another thread/service, list & decide pending approvals:
    for apr in sbx.approvals(status="pending"):
        client.approvals.approve(apr["id"], reason="Verified refund request")
        # or: client.approvals.deny(apr["id"], reason="Blocked")
```

### 3. LangChain, LangGraph & DeepAgents (Direct Provider Connections)

Tenelis delegates LLM provider connections directly to **LangChain / LangGraph / DeepAgents** — use any model (`openai:gpt-6.2-sol`, `anthropic:claude-opus-5-5`, `google_genai:gemini-2.5-pro`, `deepseek:deepseek-chat`, etc.) without waiting for custom proxy updates.

```python
from tenelis import Tenelis, tenelis_chat_model, tenelis_deep_agent

# Host-side DeepAgents / LangGraph coding agent backed by a Tenelis Firecracker VM
agent, backend = tenelis_deep_agent(
    "anthropic:claude-opus-5-5",
    system_prompt="You are a coding agent with a full Firecracker sandbox.",
    template="agent-python-4g",
)
try:
    result = agent.invoke({
        "messages": [{"role": "user", "content": "Create a pytest test and run it."}]
    })
    print(result["messages"][-1].content)
finally:
    backend.close()
```

Need LLM calls **from inside the microVM** without putting real API keys inside the VM? Use `.with_llm_provider(...)` — it allowlists the provider domain, registers the OpenBao broker rule, and sets a safe placeholder env var:

```python
with (
    client.sandbox("agent-python-4g")
    .with_llm_provider("openai", openai_key)
    .with_llm_provider("anthropic", anthropic_key)
    .start()
) as sbx:
    # Inside the VM, OPENAI_API_KEY="tenelis-broker-injected";
    # the broker injects the real key at TLS egress.
    sbx.run("python3 my_agent_script.py", check=True)
```

### 4. Checkpoints, Instant Rollback & Parallel Branching

```python
with client.sandbox("agent-4g").start() as sbx:
    sbx.write("/workspace/app.py", "print('v1')")
    cp = sbx.checkpoint("v1-clean")
    cp_id = cp["id"]

    # Experiment or corrupt workspace, then roll back byte-for-byte
    sbx.write("/workspace/app.py", "BROKEN")
    sbx.rollback(cp_id, clean=True)

    # Fork into 3 isolated parallel sandboxes from checkpoint v1
    br = sbx.branch(count=3, branch_names=["opt-a", "opt-b", "opt-c"], checkpoint_id=cp_id)
    for child_info in br["branches"]:
        child = client.sandboxes.connect(child_info["sandbox_id"])
        print(child.sandbox_id, child.read("/workspace/app.py"))
```

### 5. Persistent Volumes, Backups, Archives & Memory Snapshots

```python
vol = client.volumes.create("dataset", size_mb=512)

with client.sandbox("agent-4g").mount_volume(vol["id"], "/data").start() as sbx:
    sbx.write("/data/model.bin", b"binary-weights")
    sbx.sync_volumes()

    # On-demand workspace backup & restore
    bkp = sbx.create_backup(slot="on_demand")
    sbx.restore_backup(bkp["id"])

    # 1-to-many Firecracker memory snapshot
    snap = sbx.create_snapshot(name="warm-env")

# Export volume dump as tar.gz or spawn clones from memory snapshot
tar_gz = client.volumes.export(vol["id"])
clone = client.snapshots.spawn(snap["id"])
clone.kill(sync_volumes=False)
```

### 6. Private Tenant Mesh & Persistent Process Sessions

```python
with client.sandbox("agent-4g").start() as sbx:
    sbx.set_mesh(name="backend-api", exposed_ports=[8080], enabled=True)

    sbx.sessions.create("web")
    sbx.sessions.exec("web", "python3 -m http.server 8080", async_mode=True)

    # Reach the sandbox's port over the tenant-isolated Private Mesh
    body = client.mesh.proxy("backend-api", 8080)
    print(body[:120])
```

### 7. Serverless Functions, Durable Workflows, Task Queues, Queues & Dicts

```python
from tenelis import Cron, QueueDepthAutoscaler, Tenelis

client = Tenelis()
app = client.app("analytics")

@app.function(template="agent-4g", schedule=Cron("0 * * * *"))
def square(x: int = 2) -> int:
    return int(x) * int(x)

@app.workflow(template="agent-4g")
def approval_flow(order_id: str) -> dict:
    decision = wait_for_event("human_approval")
    return {"order_id": order_id, "decision": decision}

@app.task_queue(autoscaler=QueueDepthAutoscaler(min_containers=0, max_containers=4))
def worker(payload: dict) -> dict:
    return {"done": payload}

square.deploy()
print(square.remote(12))                       # 144
print(square.map([1, 2, 3, 4], concurrency=4)) # [1, 4, 9, 16]

q = client.compute.queue("jobs")
q.put({"id": 1})
print(q.get())

d = client.compute.dict("kv")
d["theme"] = "dark"
print(d["theme"])
```

### 8. Managed Search (Brave & Exa) & MCP Tools

```python
# Bring your own Brave/Exa keys in the console (Integrations → Managed providers), or use the platform's.
brave = client.search.brave("Firecracker microVMs", count=5)
exa = client.search.exa("AI agent sandbox isolation", num_results=5)
tools = client.mcp.tools("tools/list")
```

---

## `Tenelis` Client Namespace Cheat-Sheet

Every endpoint in the Tenelis OpenAPI 3.2.0 specification is accessible directly on `client = Tenelis()`:

| Namespace | Key Operations |
|---|---|
| `client.sandbox(tmpl)` / `client.sandboxes` | Fluent `SandboxBuilder`, `.create()`, `.connect()`, `.list()` |
| `sbx` (`Sandbox`) | `.run()`, `.exec()`, `.exec_stream()`, `.run_code()`, `.write()`, `.read()`, `.fs`, `.git`, `.desktop`, `.code_interpreter`, `.sessions`, `.checkpoint()`, `.rollback()`, `.branch()`, `.pause()`, `.resume()`, `.fork()`, `.kill()` |
| `client.volumes` | `.create()`, `.list()`, `.get()`, `.upload()`, `.download()`, `.export()`, `.import_archive()`, `.backup()`, `.backups()`, `.restore()`, `.delete()` |
| `client.snapshots` | `.list()`, `.spawn()`, `.delete()`, `.exit_list()`, `.exit_delete()` |
| `client.checkpoints` / `client.archives` | `.get()`, `.delete()`, `.list()`, `.restore()` |
| `client.images` / `client.registries` | `.build(Image.base(...))`, `.from_registry("alpine:3.20")`, `.list()`, `.get()`, registry CRUD |
| `client.secrets` / `client.approvals` | Org vault secrets CRUD, HITL `.list()`, `.approve()`, `.deny()` |
| `client.domains` / `client.certificates` | Custom domains + verification, custom TLS certificates |
| `client.webhooks` / `client.proxies` | Lifecycle webhooks (`.test()`, `.deliveries()`), workspace proxies |
| `client.mesh` | `.peers()`, `.dns()`, `.proxy()`, `.connect()` |
| `client.search` / `client.mcp` | `.brave()`, `.exa()`, `.composio()`, `.tools()` (provider keys are set in the console under Integrations) |
| `client.compute` / `client.app(name)` | Serverless functions, batches, crons, durable workflows, task queues, `Queue`, `Dict` |
| `client.billing` / `client.audit` / `client.otel` | Invoices & per-sandbox spend, forensic audit query, OTEL export (API keys are created and revoked in the Web Console) |
| `client.platform` | `.whoami()`, `.status()`, `.templates()`, `.regions()`, `.compute_tiers()`, `.account()`, `.services()` |

---

## Runnable Examples

The source distribution (`pip download tenelis --no-binary :all:`) includes an `examples/` folder with 16 self-cleaning scripts, from a five-line hello world to agents with zero-secret LLM keys:

```bash
python3 examples/01_hello.py
python3 examples/02_run_code_and_commands.py
python3 examples/03_files.py
python3 examples/04_desktop.py
python3 examples/05_fluent_client_and_streaming.py
python3 examples/06_zero_secret_broker_and_hitl.py
python3 examples/07_checkpoints_branching_and_rollback.py
python3 examples/08_volumes_snapshots_and_data_transfer.py
python3 examples/09_private_mesh_and_sessions.py
python3 examples/10_langchain_deepagents_and_zero_secret_llm.py
python3 examples/11_serverless_workflows_and_task_queues.py
python3 examples/12_managed_search_brave_and_exa.py
python3 examples/13_async_fan_out.py
python3 examples/14_live_output_background_and_terminal.py
python3 examples/15_file_transfer_and_watch.py
python3 examples/16_code_intelligence_charts_and_preview.py
```

---

## CLI Quick Reference

Installing the package provides the `tenelis-sandbox` CLI:

```bash
tenelis-sandbox create --template agent-4g --timeout 300 --allow-domain api.github.com
tenelis-sandbox exec <sandbox_id> "uname -a"
tenelis-sandbox policy <sandbox_id>
tenelis-sandbox ssh <sandbox_id>
tenelis-sandbox volume create --name mydata --size-mb 256
tenelis-sandbox spend
tenelis-sandbox audit --verify
tenelis-sandbox kill <sandbox_id>
```

---

## Development

The async code in `tenelis/_async/` is the source of truth; `tenelis/_sync/` is generated from it.

```bash
pip install -e ".[dev,otel]"
python3 scripts/unasync.py              # regenerate the sync client after editing tenelis/_async
python3 scripts/generate_models.py      # regenerate tenelis/models.py from docs/openapi.json
ruff check . && ruff format --check tenelis/_async && mypy
pytest                                  # offline tests against an in-process fake gateway
TENELIS_LIVE=1 pytest tests/test_live_features.py -s   # live checks against api.tenelis.com
```

## License

Apache-2.0 — see [LICENSE](LICENSE).
