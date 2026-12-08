# Tenelis Python SDK Examples

All examples read `TENELIS_API_KEY` (and optional `TENELIS_API_URL`, defaulting to `https://api.tenelis.com`) and clean up all resources they create.

```bash
export TENELIS_API_KEY="tnl_..."
```

| Example | What It Demonstrates |
|---|---|
| [01_hello.py](01_hello.py) | Create a sandbox, run one command, delete it (five lines) |
| [02_run_code_and_commands.py](02_run_code_and_commands.py) | `run_code()` with state and errors; `run()` with `cwd`, `env`, exit codes and a killing `timeout` |
| [03_files.py](03_files.py) | `fs`: write, list, search, replace, `chmod`, `stat`, move, `find`, remove |
| [04_desktop.py](04_desktop.py) | Open a URL in the desktop browser, take a screenshot, click and type, get a live-view link |
| [05_fluent_client_and_streaming.py](05_fluent_client_and_streaming.py) | Fluent `client.sandbox(...).start()`, `write()`, `read()`, `run()`, stateful `run_code()`, SSE `exec_stream()` |
| [06_zero_secret_broker_and_hitl.py](06_zero_secret_broker_and_hitl.py) | OpenBao zero-secret egress injection, response secret scrubbing, domain allowlists, and HITL approval flow |
| [07_checkpoints_branching_and_rollback.py](07_checkpoints_branching_and_rollback.py) | Workspace checkpoints, byte-for-byte rollback, and parallel isolated VM branching |
| [08_volumes_snapshots_and_data_transfer.py](08_volumes_snapshots_and_data_transfer.py) | Persistent volumes, tar.gz export/import across volumes, backups, and 1-to-many memory snapshots |
| [09_private_mesh_and_sessions.py](09_private_mesh_and_sessions.py) | Tenant-isolated Private Mesh HTTP proxy & TCP connect + shared cross-session sockets |
| [10_langchain_deepagents_and_zero_secret_llm.py](10_langchain_deepagents_and_zero_secret_llm.py) | LangChain `init_chat_model`, DeepAgents/LangGraph tool execution in a Firecracker VM, and zero-secret broker LLM injection |
| [11_serverless_workflows_and_task_queues.py](11_serverless_workflows_and_task_queues.py) | `@app.function`, `@app.workflow` (`wait_for_event` + `send_event`), `@app.task_queue`, distributed `Queue` & `Dict` |
| [12_managed_search_brave_and_exa.py](12_managed_search_brave_and_exa.py) | Managed Brave Search, Managed MCP `tenelis_web_search`, and Exa Neural Search |
| [13_async_fan_out.py](13_async_fan_out.py) | `AsyncSandbox`: run a test suite on three Python versions in parallel with live, prefixed output |
| [14_live_output_background_and_terminal.py](14_live_output_background_and_terminal.py) | `on_stdout`, a background server, talking to a process over stdin, scripting a PTY |
| [15_file_transfer_and_watch.py](15_file_transfer_and_watch.py) | 200 MB upload with progress, directory upload/download, watching files a job writes |
| [16_code_intelligence_charts_and_preview.py](16_code_intelligence_charts_and_preview.py) | Language server completions/symbols/hover, chart data from `run_code`, R and Java, preview URLs |
