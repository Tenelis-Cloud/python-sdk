"""Live checks of the SDK features against the real API (set TENELIS_LIVE=1 and TENELIS_API_KEY)."""

from __future__ import annotations

import asyncio
import os
import time

import pytest

from tenelis import AsyncSandbox, ClientConfig, LanguageUnavailableError, PathNotFoundError, Sandbox, models

pytestmark = [pytest.mark.live, pytest.mark.skipif(os.environ.get("TENELIS_LIVE") != "1", reason="set TENELIS_LIVE=1")]


@pytest.fixture(scope="module")
def sbx():
    s = Sandbox.create(metadata={"suite": "sdk-live-features"}, timeout=900)
    yield s
    s.kill()


def test_run_live_output_background_and_stdin(sbx):
    out = []
    res = sbx.run("for i in 1 2 3; do echo tick-$i; sleep 0.2; done; echo err >&2", on_stdout=out.append)
    assert res.ok and "tick-3" in "".join(out) and res.stderr.strip() == "err"
    slow = sbx.run("sleep 30", timeout=2)
    assert slow.timed_out and slow.exit_code == 124
    h = sbx.run("python3 -m http.server 8123", background=True)
    time.sleep(1)
    assert sbx.run("curl -s -o /dev/null -w '%{http_code}' localhost:8123").stdout == "200"
    h.kill()
    assert h.wait().exit_code != 0
    cat = sbx.commands.start("cat", stdin=True)
    cat.send_stdin("hello-stdin\n")
    for ev in cat:
        if "hello-stdin" in ev.data:
            break
    cat.kill()


def test_files_big_parallel_archive_and_watch(sbx, tmp_path):
    data = os.urandom(110 * 1024 * 1024)  # > Cloudflare 100 MB request cap: needs parts
    src = tmp_path / "big.bin"
    src.write_bytes(data)
    t0 = time.perf_counter()
    sbx.fs.upload_file(src, "/workspace/big.bin")
    up = 110 / (time.perf_counter() - t0)
    t0 = time.perf_counter()
    sbx.fs.download_file("/workspace/big.bin", tmp_path / "back.bin")
    down = 110 / (time.perf_counter() - t0)
    assert (tmp_path / "back.bin").read_bytes() == data
    print(f"\nupload {up:.1f} MB/s, download {down:.1f} MB/s")
    sbx.fs.write_many({"/workspace/many/a.txt": "A", "/workspace/many/b.txt": "B"})
    assert sbx.fs.read_many(["/workspace/many/a.txt", "/workspace/many/b.txt"]) == {"/workspace/many/a.txt": b"A", "/workspace/many/b.txt": b"B"}
    seen = []
    errors = []
    sbx.fs.watch_dir("/workspace/not-there", seen.append, on_error=errors.append)._bg.join(10)
    assert errors and isinstance(errors[0], PathNotFoundError), errors
    sbx.fs.mkdir("/workspace/watched")
    h = sbx.fs.watch_dir("/workspace/watched", seen.append, recursive=True)
    time.sleep(1)
    sbx.fs.write("/workspace/watched/new.txt", "x")
    time.sleep(2)
    h.stop()
    assert any(e.path.endswith("new.txt") for e in seen), seen


def test_code_languages(sbx):
    assert sbx.run_code("21 * 2").result == "42"
    assert sbx.run_code("[1, 2, 3].map(x => x * 2)", language="javascript").result is not None
    sbx.run_code("export GREETING=hi", language="bash")
    assert "hi" in sbx.run_code("echo $GREETING", language="bash").stdout
    with pytest.raises(LanguageUnavailableError):
        sbx.run_code("1", language="java")


def test_pty(sbx):
    term = sbx.pty.create(cols=100, rows=30)
    term.send("echo pty-$((6*7))\n")
    assert b"pty-42" in term.read_until("pty-42")
    term.send("exit\n")
    assert term.wait() == 0
    term.close()


def test_typed_info_names_and_wait():
    s = Sandbox.create(name=f"live-{int(time.time())}", timeout=300)
    try:
        info = s.info()
        assert isinstance(info, models.GetSandboxDetailsResponse) and info.status == "running"
        again = Sandbox.create(name=info.name, reuse_existing=True)
        assert again.sandbox_id == s.sandbox_id
        assert Sandbox.find(info.name).sandbox_id == s.sandbox_id
    finally:
        Sandbox.kill(s.sandbox_id)


def test_async_parallel():
    async def main() -> None:
        sbxs = await asyncio.gather(*(AsyncSandbox.create(timeout=300) for _ in range(3)))
        try:
            outs = await asyncio.gather(*(s.run(f"echo {i}") for i, s in enumerate(sbxs)))
            assert [o.stdout.strip() for o in outs] == ["0", "1", "2"]
        finally:
            await asyncio.gather(*(s.kill() for s in sbxs))

    asyncio.run(main())


def test_config_retries_and_debug(caplog):
    cfg = ClientConfig.from_env(debug=True, max_retries=1, request_timeout=30)
    with caplog.at_level("DEBUG", logger="tenelis"):
        Sandbox.list(config=cfg, limit=1)
    assert any("GET /v1/sandboxes" in r.message for r in caplog.records)


def test_agent_4g_runtime_pip_and_preview(sbx):
    """agent-4g: Node 24 LTS, pip installs work (no PEP 668 block), preview URL helpers."""
    assert sbx.run("node --version").stdout.startswith("v24.")
    res = sbx.run("pip install -q cowsay && python3 -c 'import cowsay; print(cowsay.__name__)'")
    assert res.ok and res.stdout.strip() == "cowsay", res.stderr
    sbx.run("mkdir -p /tmp/site && echo preview-ok > /tmp/site/index.html")
    srv = sbx.run("cd /tmp/site && python3 -m http.server 3000", background=True)
    time.sleep(1.5)
    import urllib.request

    url = sbx.private_preview_url(3000, "/index.html")
    assert sbx.get_host(3000) == f"3000-{sbx.sandbox_id}.tenelis.com" and url.startswith(sbx.preview_url(3000, "/index.html"))
    # Cloudflare's browser check rejects the default "Python-urllib" User-Agent (error 1010)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "tenelis-sdk-test"}), timeout=30) as r:
        assert r.read().decode().strip() == "preview-ok"
    srv.kill()


def test_lsp_python_and_typescript(sbx):
    sbx.fs.write("/workspace/lsp/app.py", "import os\n\nclass Greeter:\n    def hello(self, name: str) -> str:\n        return 'hi ' + name\n\nos.pa\n")
    with sbx.create_lsp_server("python", "/workspace/lsp") as lsp:
        items = lsp.completions("app.py", 6, 5)
        assert "path" in items.labels, items.labels[:20]
        syms = lsp.document_symbols("app.py")
        assert any(s.name == "Greeter" and s.kind == "class" for s in syms)
        hov = lsp.hover("app.py", 2, 8)
        assert hov is None or "Greeter" in hov.contents
    sbx.fs.write("/workspace/lsp/index.ts", "const greeting: string = 'hi';\ngreeting.toU\n")
    with sbx.create_lsp_server("typescript", "/workspace/lsp") as ts:
        labels = ts.completions("index.ts", 1, 11).labels
        assert "toUpperCase" in labels, labels[:20]
        diags = ts.wait_for_diagnostics("index.ts", timeout=30)
        assert any(d.severity == "error" for d in diags), diags
    with Sandbox.create("base", timeout=120) as bare:  # no language servers in the minimal template
        with pytest.raises(LanguageUnavailableError):
            bare.create_lsp_server("python", "/tmp").start()


def test_chart_data(sbx):
    sbx.run("pip install -q matplotlib")
    res = sbx.run_code(
        "import matplotlib.pyplot as plt\n"
        "fig, ax = plt.subplots(); ax.bar(['a', 'b'], [3, 5], label='q1'); ax.set_ylabel('Revenue (USD)'); ax.set_title('Sales')\n"
        "plt.show()"
    )
    assert res.ok, res.error
    chart = res.chart
    assert chart is not None and chart.type == "bar" and chart.title == "Sales" and chart.y_unit == "USD"
    assert [(e.label, e.value) for e in chart.elements] == [("a", 3.0), ("b", 5.0)]
    assert res.png and res.png.startswith(b"\x89PNG")


def test_code_interpreter_template_languages():
    with Sandbox.create("code-interpreter", timeout=600) as ci:
        assert ci.run_code("sum(1:10)", language="r").stdout.strip().endswith("55")
        java = ci.run_code('System.out.println(String.join("-", "a", "b"));', language="java")
        assert java.ok and java.stdout.strip() == "a-b", (java.stdout, java.error)
        ts = ci.run_code("const n: number = 6 * 7; n", language="typescript")
        assert ts.ok and ts.result == "42", (ts.result, ts.error)
        res = ci.run_code("import matplotlib.pyplot as plt; plt.plot([1, 2, 3], [2, 4, 8], label='x'); plt.show()")
        assert res.chart is not None and res.chart.type == "line" and res.chart.elements[0].y == [2.0, 4.0, 8.0]


@pytest.mark.parametrize("major", [18, 20, 22, 24, 26])
def test_node_templates(major):
    with Sandbox.create(f"node-{major}", timeout=120) as s:
        assert s.run("node --version").stdout.startswith(f"v{major}.")
        assert s.run("pip install -q six && python3 -c 'import six'").ok


@pytest.mark.parametrize("template", ["agent-4g", "agent-1g", "code-interpreter", "node-18", "node-26", "playground", "claude-code", "agent-dind-4g"])
def test_workspace_writable_by_default_user(template):
    with Sandbox.create(template, timeout=120) as s:
        res = s.run("touch /workspace/.probe && mkdir -p /workspace/d && echo ok")
        assert res.stdout.strip() == "ok", (template, res.stderr)
