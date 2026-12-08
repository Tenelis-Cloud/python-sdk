"""Offline tests of the sync client against the fake gateway (real HTTP, pooling, SSE, WebSocket)."""

from __future__ import annotations

import os

import pytest

from tenelis import (
    AuthenticationError,
    ClientConfig,
    CodeExecutionError,
    CommandError,
    CommandHandle,
    ExecResult,
    LanguageUnavailableError,
    NameTakenError,
    PathNotFoundError,
    Sandbox,
    SandboxNotFoundError,
    ServiceUnavailableError,
    Tenelis,
    models,
)
from tenelis import _sync as sync_pkg
from tenelis._async import filesystem as afs


def test_hello_and_context_manager(cfg, gw):
    with Sandbox.create(config=cfg) as sbx:
        res = sbx.run('echo "Hello"')
        assert isinstance(res, ExecResult) and res.ok and res.stdout == 'ran: echo "Hello"\n'
    assert gw.sandboxes[sbx.sandbox_id]["status"] == "deleted"


def test_create_payload_and_typed_info(cfg, gw):
    sbx = Sandbox.create("agent-4g", config=cfg, env_vars={"A": "1"}, metadata={"team": "x"}, cpu_count=4, allowed_domains=["pypi.org"])
    body = gw.sandboxes[sbx.sandbox_id]["body"]
    assert body["templateID"] == "agent-4g" and body["envVars"] == {"A": "1"} and body["cpu_count"] == 4
    assert body["broker"]["allowed_domains"] == ["pypi.org"]
    info = sbx.info()
    assert isinstance(info, models.GetSandboxDetailsResponse) and isinstance(info, dict)
    assert info.status == "running" and info["status"] == "running"
    assert info.resources is not None and info.resources.memory_mb == 4096
    assert sbx.is_running()
    sbx.kill()


def test_run_errors_timeout_and_check(cfg):
    sbx = Sandbox.create(config=cfg)
    res = sbx.run("exit 3")
    assert res.exit_code == 3 and not res.ok and res.stderr == "boom\n"
    with pytest.raises(CommandError) as e:
        sbx.run("exit 2", check=True)
    assert e.value.exit_code == 2
    slow = sbx.run("sleep 30", timeout=1)
    assert slow.timed_out and slow.exit_code == 124 and not slow.ok
    sbx.kill()


def test_live_output_callbacks(cfg):
    sbx = Sandbox.create(config=cfg)
    out, err = [], []
    res = sbx.run("make", on_stdout=out.append, on_stderr=err.append)
    assert out == ["line 0\n", "line 1\n", "line 2\n"] and err == ["warn\n"]
    assert res.exit_code == 0 and res.stdout == "line 0\nline 1\nline 2\n"
    sbx.kill()


def test_background_handle_iterate_stdin_and_kill(cfg):
    sbx = Sandbox.create(config=cfg)
    h = sbx.run("npm run dev", background=True)
    assert isinstance(h, CommandHandle) and h.pid >= 100
    events = list(h)
    assert [e.type for e in events] == ["stdout", "stdout", "stdout", "stderr"] and h.exit_code == 0
    assert [p.pid for p in sbx.commands.list()][-1] == h.pid
    cat = sbx.commands.start("cat", stdin=True)
    cat.send_stdin("hi\n")
    for ev in cat:
        if "echo: hi" in ev.data:
            break
    cat.kill()
    res = cat.wait()
    assert res.exit_code == 137 and "echo: hi\n" in res.stdout
    sbx.kill()


def test_files_roundtrip_multipart_and_progress(cfg, gw, monkeypatch):
    monkeypatch.setattr(afs, "PART_SIZE", 1024)
    monkeypatch.setattr(sync_pkg.filesystem, "PART_SIZE", 1024)
    sbx = Sandbox.create(config=cfg)
    data = os.urandom(5000)
    seen = []
    w = sbx.fs.write("/workspace/blob.bin", data, on_progress=lambda done, total: seen.append((done, total)))
    assert w.bytes == 5000 and bytes(gw.files["/workspace/blob.bin"]) == data
    assert seen[-1] == (5000, 5000) and len(seen) == 5
    puts = [r for r in gw.requests if r["method"] == "PUT" and sbx.sandbox_id in r["path"] and r["query"].get("path") == "/workspace/blob.bin"]
    assert "offset" not in puts[0]["query"] and sorted(int(r["query"]["offset"]) for r in puts[1:]) == [1024, 2048, 3072, 4096]
    assert sbx.fs.read("/workspace/blob.bin") == data
    sbx.fs.write("/workspace/a.txt", "x" * 3000, gzip=True)
    assert sbx.fs.read_text("/workspace/a.txt") == "x" * 3000
    sbx.kill()


def test_upload_download_file_and_dirs(cfg, tmp_path):
    sbx = Sandbox.create(config=cfg)
    src = tmp_path / "in.bin"
    src.write_bytes(b"abc" * 1000)
    sbx.fs.upload_file(src, "/workspace/in.bin")
    out = tmp_path / "sub" / "out.bin"
    sbx.fs.download_file("/workspace/in.bin", out)
    assert out.read_bytes() == b"abc" * 1000
    proj = tmp_path / "proj"
    (proj / "pkg").mkdir(parents=True)
    (proj / "pkg" / "m.py").write_bytes(b"print(1)\n")  # bytes: write_text would add \r\n on Windows
    (proj / "node_modules").mkdir()
    (proj / "node_modules" / "skip.js").write_text("x")
    sbx.fs.upload_dir(proj, "/workspace/proj")
    got = sbx.fs.read_many(["/workspace/proj/pkg/m.py"])
    assert got == {"/workspace/proj/pkg/m.py": b"print(1)\n"}
    dest = tmp_path / "dl"
    sbx.fs.download_dir("/workspace/proj", dest)
    assert (dest / "pkg" / "m.py").read_text() == "print(1)\n" and not (dest / "node_modules").exists()
    sbx.fs.write_many({"/workspace/w/1.txt": "one", "/workspace/w/2.txt": b"two"})
    assert sbx.fs.read_text("/workspace/w/2.txt") == "two"
    sbx.kill()


def test_fs_metadata_search_replace_find(cfg):
    sbx = Sandbox.create(config=cfg)
    sbx.fs.write("/workspace/src/s.py", "version = 'v1.2.0'  # a.b\n")
    assert [m.line for m in sbx.fs.search("a.b", "/workspace/src")] == [1]
    assert sbx.fs.search("a.z", "/workspace/src") == []  # literal: "." is not a wildcard
    r = sbx.fs.replace("v1.2.0", "v1.3.0", "/workspace/src")
    assert r.replacements == 1 and "v1.3.0" in sbx.fs.read_text("/workspace/src/s.py")
    assert sbx.fs.find("*.py", "/workspace/src") == ["/workspace/src/s.py"]
    st = sbx.fs.stat("/workspace/src/s.py")
    assert st.owner == "user" and st.size > 0
    assert sbx.fs.exists("/workspace/src/s.py") and not sbx.fs.exists("/workspace/missing")
    with pytest.raises(PathNotFoundError):
        sbx.fs.read("/workspace/missing")
    sbx.kill()


def test_watch_iter_and_callback(cfg):
    sbx = Sandbox.create(config=cfg)
    events = list(sbx.fs.watch("/workspace"))
    assert [(e.type, e.path) for e in events] == [("create", "/workspace/a.txt"), ("write", "/workspace/a.txt"), ("remove", "/workspace/a.txt")]
    got = []
    h = sbx.fs.watch_dir("/workspace", got.append, recursive=True)
    h._bg.join(5)
    assert len(got) == 3
    h.stop()
    sbx.kill()


def test_code_languages_rich_results_and_errors(cfg):
    sbx = Sandbox.create(config=cfg)
    sbx.run_code("x = 42")
    assert sbx.run_code("x").result == "42"
    assert sbx.run_code("x", language="javascript").result == "x"  # separate context per language
    bad = sbx.run_code("1/0")
    assert not bad.ok and bad.error.endswith("division by zero")
    with pytest.raises(CodeExecutionError):
        sbx.run_code("1/0", check=True)
    chart = sbx.run_code("chart")
    assert chart.png and chart.png.startswith(b"\x89PNG") and chart.results[0].is_main_result
    with pytest.raises(LanguageUnavailableError):
        sbx.run_code("1", language="r")
    sbx.kill()


def test_pty_session(cfg):
    sbx = Sandbox.create(config=cfg)
    term = sbx.pty.create(cols=100, rows=30)
    assert term.recv() == b"$ "
    term.send("ls\n")
    assert term.recv() == b"out:ls\n"
    term.resize(120, 40)
    assert term.recv() == b"resized 120x40"
    term.send("exit\n")
    assert term.wait() == 0
    term.close()
    sbx.kill()


def test_desktop(cfg):
    sbx = Sandbox.create("agent-desktop-4g", config=cfg)
    assert sbx.desktop.screenshot().startswith(b"\x89PNG")
    assert sbx.desktop.screen_size() == (1280, 800)
    sbx.desktop.launch("https://example.com")
    sbx.kill()


def test_names_find_and_static_kill(cfg, gw):
    a = Sandbox.create(name="web-1", config=cfg)
    with pytest.raises(NameTakenError):
        Sandbox.create(name="web-1", config=cfg)
    b = Sandbox.create(name="web-1", reuse_existing=True, config=cfg)
    assert b.sandbox_id == a.sandbox_id
    found = Sandbox.find("web-1", config=cfg)
    assert found is not None and found.sandbox_id == a.sandbox_id
    Sandbox.kill(a.sandbox_id, config=cfg)
    assert gw.sandboxes[a.sandbox_id]["status"] == "deleted"
    assert Sandbox.find("nope", config=cfg) is None


def test_wait_and_pause_connect(cfg):
    sbx = Sandbox.create(config=cfg)
    sbx.pause()
    sbx.wait("paused", timeout=2, poll_interval=0.01)
    Sandbox.connect(sbx.sandbox_id, config=cfg)
    assert sbx.wait("running", timeout=2).status == "running"
    sbx.kill()


def test_errors_and_retries(cfg, gw):
    with pytest.raises(SandboxNotFoundError) as e:
        Sandbox("sbx_missing_0000000001", config=cfg).info()
    assert e.value.status == 404 and e.value.reason == "not_found"
    gw.fail_next.extend([503, 503])
    assert Sandbox.list(config=cfg) is not None  # retried twice, then succeeds
    gw.fail_next.extend([503, 503, 503])
    with pytest.raises(ServiceUnavailableError):
        Sandbox.list(config=cfg)
    gw.fail_next.clear()
    with pytest.raises(AuthenticationError):
        Sandbox.list(config=ClientConfig(api_key="tnl_wrong", api_url=gw.url))


def test_client_object_resources_and_image_logs(cfg):
    t = Tenelis(config=cfg)
    vols = t.volumes.list()
    assert vols[0]["id"] == "vol_1"
    logs = []
    from tenelis import Image

    built = t.images.build(Image.base("agent-4g").pip_install("pandas"), on_log=logs.append)
    assert [e.type for e in logs] == ["log", "log", "done"] and built["status"] == "ready"
    with t.sandbox("agent-4g").timeout(60).start() as sbx:
        assert sbx.run("true").ok


def test_lsp_completions_symbols_diagnostics(cfg, gw):
    from tenelis import CompletionList, LanguageUnavailableError, LspSymbol, TenelisError

    sbx = Sandbox.create(config=cfg)
    sbx.fs.write("/workspace/app/main.py", "import os\nprint('hi')\n")
    with sbx.create_lsp_server("python", "/workspace/app") as lsp:
        assert lsp.capabilities["documentSymbolProvider"] is True
        items = lsp.completions("main.py", 1, 3)  # relative to the project; opens the file first
        assert isinstance(items, CompletionList) and items.labels == ["greet", "GREETING"]
        assert items.items[0].kind == "function" and items.items[0].detail == "at 1:3"
        assert gw.lsp_opened[-1]["uri"] == "file:///workspace/app/main.py" and gw.lsp_opened[-1]["languageId"] == "python"
        assert gw.lsp_opened[-1]["text"].startswith("import os")
        syms = lsp.document_symbols("main.py")
        assert isinstance(syms[0], LspSymbol) and (syms[0].name, syms[0].kind) == ("Greeter", "class")
        assert syms[0].children[0].name == "hello" and syms[0].line == 0
        found = lsp.workspace_symbols("gre")
        assert found[0].kind == "function" and found[0].path == "/workspace/app/app.py"
        assert "def greet" in lsp.hover("main.py", (0, 1)).contents
        assert lsp.definition("main.py", 0, 1)[0].path == "/workspace/app/app.py"
        assert len(lsp.references("main.py", 0, 1)) == 2
        diags = lsp.diagnostics("main.py")
        assert diags and diags[0].severity == "warning" and diags[0].message == "unused import" and diags[0].range.start.line == 2
        assert gw.lsp_client_replies and gw.lsp_client_replies[-1] == {"jsonrpc": "2.0", "id": "cfg-1", "result": [None]}
        with pytest.raises(TenelisError, match="method not found"):
            lsp.request("boom", {})
    assert not lsp.is_running
    with pytest.raises(LanguageUnavailableError):
        sbx.create_lsp_server("cobol").start()
    sbx.kill()


def test_chart_data_and_preview_hosts(cfg):
    sbx = Sandbox.create(config=cfg)
    res = sbx.run_code("chart")
    chart = res.chart
    assert chart is not None and chart.type == "superchart" and chart.title == "Sales"
    line, bar = chart.charts
    assert line.y_unit == "USD" and line.elements[0].points == [[2024, 1.0], [2025, 2.5]] and line.elements[0].y == [1.0, 2.5]
    assert bar.orientation == "horizontal" and bar.elements[0].value == 3.0 and bar.elements[0].group == "q1"
    assert res.results[0].chart is chart and res.png.startswith(b"\x89PNG")
    host = sbx.get_host(3000)
    assert host == f"3000-{sbx.sandbox_id}.tenelis.com"
    assert sbx.preview_url(3000, "/docs") == f"https://{host}/docs"
    sbx.kill()


def test_custom_user_agent_on_http_and_websocket(cfg, gw, monkeypatch):
    import dataclasses

    custom = dataclasses.replace(cfg, user_agent="acme-agent/2.1 (+https://acme.test)")
    sbx = Sandbox.create(config=custom)
    sbx.run("true")
    with sbx.create_lsp_server("python"):
        pass
    seen = {r["path"]: r["headers"].get("User-Agent") for r in gw.requests if sbx.sandbox_id in r["path"]}
    assert seen and set(seen.values()) == {"acme-agent/2.1 (+https://acme.test)"}, seen
    sbx.kill()
    plain = Sandbox.create(config=cfg)  # default: browser-like UA; the SDK identifies itself in X-Tenelis-SDK
    sent = gw.requests[-1]["headers"]
    assert sent["User-Agent"].startswith("Mozilla/5.0 ") and "Chrome/" in sent["User-Agent"]
    assert sent["X-Tenelis-SDK"].startswith("tenelis-python/")
    plain.kill()
    monkeypatch.setenv("TENELIS_USER_AGENT", "from-env/1")
    from tenelis import ClientConfig

    assert ClientConfig.from_env().user_agent == "from-env/1"
