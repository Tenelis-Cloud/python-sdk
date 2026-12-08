"""Offline tests of the async client (aiohttp transport) against the fake gateway."""

from __future__ import annotations

import asyncio
import os

import pytest

from tenelis import (
    AsyncCommandHandle,
    AsyncSandbox,
    AsyncTenelis,
    CodeExecutionError,
    CommandError,
    ExecResult,
    Image,
    NameTakenError,
    PathNotFoundError,
    SandboxNotFoundError,
    ServiceUnavailableError,
    TenelisError,
    models,
)
from tenelis._async import filesystem as afs


async def test_hello_async_context_manager(cfg, gw):
    async with await AsyncSandbox.create(config=cfg) as sbx:
        res = await sbx.run('echo "Hello"')
        assert isinstance(res, ExecResult) and res.stdout == 'ran: echo "Hello"\n'
    assert gw.sandboxes[sbx.sandbox_id]["status"] == "deleted"


async def test_concurrent_sandboxes_share_pool(cfg):
    sandboxes = await asyncio.gather(*(AsyncSandbox.create(config=cfg) for _ in range(8)))
    results = await asyncio.gather(*(s.run(f"echo {i}") for i, s in enumerate(sandboxes)))
    assert [r.stdout for r in results] == [f"ran: echo {i}\n" for i in range(8)]
    await asyncio.gather(*(s.kill() for s in sandboxes))


async def test_typed_info_and_errors(cfg, gw):
    sbx = await AsyncSandbox.create(config=cfg)
    info = await sbx.info()
    assert isinstance(info, models.GetSandboxDetailsResponse) and info.status == "running"
    with pytest.raises(CommandError):
        await sbx.run("exit 5", check=True)
    assert (await sbx.run("sleep 9", timeout=1)).timed_out
    await sbx.kill()
    with pytest.raises(SandboxNotFoundError):
        await AsyncSandbox("sbx_missing_0000000002", config=cfg).info()
    gw.fail_next.extend([503, 503, 503])
    with pytest.raises(ServiceUnavailableError):
        await AsyncSandbox.list(config=cfg)


async def test_live_output_and_background(cfg):
    sbx = await AsyncSandbox.create(config=cfg)
    seen = []

    async def on_out(chunk: str) -> None:  # async callbacks work too
        seen.append(chunk)

    res = await sbx.run("make", on_stdout=on_out, on_stderr=seen.append)
    assert res.exit_code == 0 and seen == ["line 0\n", "line 1\n", "line 2\n", "warn\n"]
    h = await sbx.run("npm run dev", background=True)
    assert isinstance(h, AsyncCommandHandle)
    types = [e.type async for e in h]
    assert types == ["stdout", "stdout", "stdout", "stderr"] and h.exit_code == 0
    assert (await h.wait()).stdout.startswith("line 0")
    await sbx.kill()


async def test_files_multipart_parallel(cfg, gw, monkeypatch):
    monkeypatch.setattr(afs, "PART_SIZE", 1000)
    sbx = await AsyncSandbox.create(config=cfg)
    data = os.urandom(4500)
    progress = []
    res = await sbx.fs.write("/workspace/big.bin", data, on_progress=lambda d, t: progress.append(d), concurrency=3)
    assert res.bytes == 4500 and bytes(gw.files["/workspace/big.bin"]) == data and progress[-1] == 4500
    chunks = [c async for c in sbx.fs.read_stream("/workspace/big.bin", chunk_size=1000)]
    assert b"".join(chunks) == data
    with pytest.raises(PathNotFoundError):
        await sbx.fs.read("/nope")
    await sbx.kill()


async def test_upload_dir_watch_code_pty(cfg, tmp_path):
    sbx = await AsyncSandbox.create(config=cfg)
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "x.txt").write_text("hello")
    await sbx.fs.upload_dir(tmp_path / "a", "/workspace/a")
    assert await sbx.fs.read_text("/workspace/a/x.txt") == "hello"
    events = [e async for e in sbx.fs.watch("/workspace")]
    assert [e.type for e in events] == ["create", "write", "remove"]
    got = []
    handle = await sbx.fs.watch_dir("/workspace", got.append)
    await handle._bg.join(5)
    assert len(got) == 3
    await handle.stop()
    await sbx.run_code("y = 7")
    assert (await sbx.run_code("y")).result == "7"
    with pytest.raises(CodeExecutionError):
        await sbx.run_code("1/0", check=True)
    term = await sbx.pty.create()
    assert await term.recv() == b"$ "
    await term.send("pwd\n")
    assert await term.recv() == b"out:pwd\n"
    await term.send("exit\n")
    assert await term.wait() == 0
    await term.close()
    await sbx.kill()


async def test_names_and_static_kill(cfg, gw):
    a = await AsyncSandbox.create(name="api-1", config=cfg)
    with pytest.raises(NameTakenError):
        await AsyncSandbox.create(name="api-1", config=cfg)
    found = await AsyncSandbox.find("api-1", config=cfg)
    assert found is not None and found.sandbox_id == a.sandbox_id
    await AsyncSandbox.kill(a.sandbox_id, config=cfg)
    assert gw.sandboxes[a.sandbox_id]["status"] == "deleted"


async def test_async_client_builder_and_image_logs(cfg):
    async with AsyncTenelis(config=cfg) as t:
        logs = []
        built = await t.images.build(Image.base("agent-4g"), on_log=logs.append)
        assert logs[-1].type == "done" and built["status"] == "ready"
        async with t.sandbox("agent-4g").timeout(60) as sbx:
            assert (await sbx.run("true")).ok
        assert (await t.volumes.list())[0]["id"] == "vol_1"


async def test_watch_errors(cfg):
    sbx = await AsyncSandbox.create(config=cfg)
    with pytest.raises(PathNotFoundError):
        [e async for e in sbx.fs.watch("/workspace/missing")]
    with pytest.raises(TenelisError, match="directory removed"):
        [e async for e in sbx.fs.watch("/workspace/broken")]
    errors: list = []
    handle = await sbx.fs.watch_dir("/workspace/missing", lambda e: None, on_error=errors.append)
    await handle._bg.join(5)
    assert len(errors) == 1 and isinstance(errors[0], PathNotFoundError)
    await sbx.kill()


async def test_async_lsp(cfg, gw):
    sbx = await AsyncSandbox.create(config=cfg)
    lsp = sbx.create_lsp_server("typescript", "/workspace")
    await lsp.start()
    await lsp.did_open("src/index.ts", "const x: number = 1\n")
    got = await asyncio.gather(lsp.completions("src/index.ts", 0, 6), lsp.document_symbols("src/index.ts"))  # serialized safely
    assert got[0].labels[0] == "greet" and got[1][0].name == "Greeter"
    assert gw.lsp_opened[-1]["languageId"] == "typescript" and gw.lsp_opened[-1]["uri"] == "file:///workspace/src/index.ts"
    await sbx.fs.write("/workspace/src/other.ts", "import fs from 'fs'\n")
    diags = await lsp.wait_for_diagnostics("src/other.ts", timeout=5)
    assert diags and diags[0].message == "unused import" and diags[0].path == "/workspace/src/other.ts"
    await lsp.stop()
    await sbx.kill()
