"""A small in-process fake of the Tenelis gateway for offline tests (aiohttp server on 127.0.0.1)."""

from __future__ import annotations

import asyncio
import base64
import gzip
import io
import json
import tarfile
import threading
import time
from typing import Any, Dict, List, Optional

from aiohttp import WSMsgType, web

KEY = "tnl_test"


class FakeGateway:
    def __init__(self) -> None:
        self.files: Dict[str, bytearray] = {}
        self.sandboxes: Dict[str, Dict[str, Any]] = {}
        self.requests: List[Dict[str, Any]] = []
        self.fail_next: List[int] = []  # statuses to return for the next requests (retry tests)
        self.lsp_opened: List[Dict[str, Any]] = []
        self.lsp_client_replies: List[Dict[str, Any]] = []
        self.processes: Dict[int, Dict[str, Any]] = {}
        self.ctx: Dict[str, Any] = {}
        self.next_pid = 100
        self.loop: Optional[asyncio.AbstractEventLoop] = None
        self.url = ""
        self._thread: Optional[threading.Thread] = None
        self._runner: Optional[web.AppRunner] = None

    # -- lifecycle ----------------------------------------------------------------------------
    def start(self) -> "FakeGateway":
        ready = threading.Event()

        def run() -> None:
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            app = web.Application(middlewares=[self._mw], client_max_size=1024**3)
            r = app.router
            r.add_post("/v1/sandboxes", self.create)
            r.add_get("/v1/sandboxes", self.list_sbx)
            r.add_get("/v1/sandboxes/{id}", self.info)
            r.add_delete("/v1/sandboxes/{id}", self.delete)
            r.add_post("/v1/sandboxes/{id}/connect", self.connect)
            r.add_post("/v1/sandboxes/{id}/pause", self.pause)
            r.add_post("/v1/sandboxes/{id}/exec", self.exec)
            r.add_post("/v1/sandboxes/{id}/processes", self.proc_start)
            r.add_get("/v1/sandboxes/{id}/processes", self.proc_list)
            r.add_get("/v1/sandboxes/{id}/processes/{pid}", self.proc_get)
            r.add_get("/v1/sandboxes/{id}/processes/{pid}/events", self.proc_events)
            r.add_get("/v1/sandboxes/{id}/processes/{pid}/output", self.proc_output)
            r.add_post("/v1/sandboxes/{id}/processes/{pid}/stdin", self.proc_stdin)
            r.add_post("/v1/sandboxes/{id}/processes/{pid}/signal", self.proc_signal)
            r.add_get("/v1/sandboxes/{id}/files", self.file_get)
            r.add_put("/v1/sandboxes/{id}/files", self.file_put)
            r.add_post("/v1/sandboxes/{id}/files/archive", self.archive_put)
            r.add_get("/v1/sandboxes/{id}/files/archive", self.archive_get)
            r.add_get("/v1/sandboxes/{id}/fs/list", self.fs_list)
            r.add_get("/v1/sandboxes/{id}/fs/stat", self.fs_stat)
            r.add_post("/v1/sandboxes/{id}/fs/search", self.fs_search)
            r.add_post("/v1/sandboxes/{id}/fs/replace", self.fs_replace)
            r.add_post("/v1/sandboxes/{id}/fs/find", self.fs_find)
            r.add_post("/v1/sandboxes/{id}/fs/chmod", self.ok)
            r.add_post("/v1/sandboxes/{id}/fs/mkdir", self.ok)
            r.add_get("/v1/sandboxes/{id}/fs/watch", self.fs_watch)
            r.add_post("/v1/sandboxes/{id}/code/run", self.code_run)
            r.add_get("/v1/sandboxes/{id}/desktop/screenshot", self.screenshot)
            r.add_get("/v1/sandboxes/{id}/desktop/screen", self.screen)
            r.add_post("/v1/sandboxes/{id}/desktop/launch", self.ok)
            r.add_get("/v1/sandboxes/{id}/terminal", self.terminal)
            r.add_get("/v1/sandboxes/{id}/lsp", self.lsp)
            r.add_post("/v1/images/build", self.image_build)
            r.add_get("/v1/images/{image_id}/logs", self.image_logs)
            r.add_get("/v1/images/{image_id}", self.image_get)
            r.add_get("/v1/volumes", self.volumes)
            self._runner = web.AppRunner(app)
            self.loop.run_until_complete(self._runner.setup())
            site = web.TCPSite(self._runner, "127.0.0.1", 0)
            self.loop.run_until_complete(site.start())
            port = site._server.sockets[0].getsockname()[1]  # type: ignore[union-attr]
            self.url = f"http://127.0.0.1:{port}"
            ready.set()
            self.loop.run_forever()

        self._thread = threading.Thread(target=run, daemon=True)
        self._thread.start()
        ready.wait(10)
        return self

    def stop(self) -> None:
        if self.loop is not None:
            fut = asyncio.run_coroutine_threadsafe(self._runner.cleanup(), self.loop)  # type: ignore[union-attr]
            fut.result(5)
            self.loop.call_soon_threadsafe(self.loop.stop)

    # -- helpers ------------------------------------------------------------------------------
    @web.middleware
    async def _mw(self, request: web.Request, handler: Any) -> web.StreamResponse:
        self.requests.append({"method": request.method, "path": request.path, "query": dict(request.query), "headers": dict(request.headers)})
        if request.headers.get("X-API-Key") != KEY:
            return web.json_response({"code": 401, "error": "bad key", "message": "invalid API key", "reason": "unauthorized"}, status=401)
        if self.fail_next:
            status = self.fail_next.pop(0)
            return web.json_response({"code": status, "message": "try again", "reason": "unavailable"}, status=status, headers={"Retry-After": "0"})
        return await handler(request)

    @staticmethod
    def err(status: int, reason: str, msg: str) -> web.Response:
        return web.json_response({"code": status, "error": msg, "message": msg, "reason": reason}, status=status)

    def sbx(self, request: web.Request) -> Optional[Dict[str, Any]]:
        return self.sandboxes.get(request.match_info["id"])

    async def ok(self, request: web.Request) -> web.Response:
        return web.json_response({"ok": True})

    # -- sandboxes ----------------------------------------------------------------------------
    async def create(self, request: web.Request) -> web.Response:
        body = await request.json()
        name = body.get("name")
        if name:
            for sid, s in self.sandboxes.items():
                if s.get("name") == name and s.get("status") != "deleted":
                    if body.get("reuse_existing"):
                        return web.json_response({"sandboxID": sid, "name": name}, status=200)
                    return self.err(409, "name_taken", f"a sandbox named {name} exists")
        sid = f"sbx{len(self.sandboxes) + 1:017d}"
        self.sandboxes[sid] = {"status": "running", "name": name, "template": body.get("templateID"), "body": body}
        return web.json_response({"sandboxID": sid, "templateID": body.get("templateID"), "name": name}, status=201)

    async def list_sbx(self, request: web.Request) -> web.Response:
        items = [{"sandboxID": k, "state": v["status"], "name": v.get("name")} for k, v in self.sandboxes.items() if v["status"] != "deleted"]
        if request.query.get("name"):
            items = [i for i in items if i["name"] == request.query["name"]]
        if request.query.get("paginated") == "true":
            return web.json_response({"items": items, "next_token": "", "has_more": False, "total": len(items)})
        return web.json_response(items)

    async def info(self, request: web.Request) -> web.Response:
        s = self.sbx(request)
        if s is None:
            return self.err(404, "not_found", "sandbox not found")
        return web.json_response({"sandbox_id": request.match_info["id"], "status": s["status"], "name": s.get("name"), "resources": {"cpu": 2, "memory_mb": 4096, "disk_mb": 8192}})

    async def delete(self, request: web.Request) -> web.Response:
        s = self.sbx(request)
        if s is None:
            return self.err(404, "not_found", "sandbox not found")
        s["status"] = "deleted"
        return web.json_response({"deleted": True, "cost_usd": 0.01})

    async def connect(self, request: web.Request) -> web.Response:
        s = self.sbx(request)
        if s is None:
            return self.err(404, "not_found", "sandbox not found")
        s["status"] = "running"
        return web.json_response({"sandboxID": request.match_info["id"]})

    async def pause(self, request: web.Request) -> web.Response:
        s = self.sbx(request)
        assert s is not None
        s["status"] = "paused"
        return web.json_response({})

    async def exec(self, request: web.Request) -> web.Response:
        body = await request.json()
        cmd = body["command"]
        if cmd.startswith("sleep") and body.get("timeout_seconds"):
            return web.json_response({"stdout": "", "stderr": "", "exit_code": 124, "timed_out": True})
        if cmd.startswith("exit "):
            return web.json_response({"stdout": "", "stderr": "boom\n", "exit_code": int(cmd.split()[1])})
        return web.json_response({"stdout": f"ran: {cmd}\n", "stderr": "", "exit_code": 0})

    # -- processes ----------------------------------------------------------------------------
    async def proc_start(self, request: web.Request) -> web.Response:
        body = await request.json()
        pid = self.next_pid
        self.next_pid += 1
        lines = [{"seq": i, "type": "stdout", "data": f"line {i}\n"} for i in range(3)]
        lines.append({"seq": 3, "type": "stderr", "data": "warn\n"})
        self.processes[pid] = {"pid": pid, "command": body["command"], "tag": body.get("tag", ""), "events": lines, "running": True, "exit_code": None, "stdin": []}
        return web.json_response({"pid": pid, "tag": body.get("tag", ""), "command": body["command"], "started_at": "now"}, status=201)

    def _info(self, p: Dict[str, Any]) -> Dict[str, Any]:
        return {"pid": p["pid"], "command": p["command"], "tag": p["tag"], "running": p["running"], "exit_code": p["exit_code"], "timed_out": False, "started_at": "now"}

    async def proc_list(self, request: web.Request) -> web.Response:
        return web.json_response({"processes": [self._info(p) for p in self.processes.values()]})

    async def proc_get(self, request: web.Request) -> web.Response:
        p = self.processes.get(int(request.match_info["pid"]))
        if p is None:
            return self.err(404, "not_found", "no such process")
        return web.json_response(self._info(p))

    async def proc_events(self, request: web.Request) -> web.StreamResponse:
        p = self.processes[int(request.match_info["pid"])]
        offset = int(request.query.get("offset", "0"))
        resp = web.StreamResponse(headers={"Content-Type": "text/event-stream"})
        await resp.prepare(request)
        for ev in p["events"]:
            if ev["seq"] >= offset:
                await resp.write(f"data: {json.dumps(ev)}\n\n".encode())
                await asyncio.sleep(0.01)
        while p["running"] and not p.get("killed"):
            await asyncio.sleep(0.02)
            if p["stdin"]:
                data = p["stdin"].pop(0)
                seq = len(p["events"])
                ev = {"seq": seq, "type": "stdout", "data": f"echo: {data}"}
                p["events"].append(ev)
                await resp.write(f"data: {json.dumps(ev)}\n\n".encode())
            if not p.get("stdin_mode") and p["command"] != "cat":
                break
        code = 137 if p.get("killed") else 0
        p["running"], p["exit_code"] = False, code
        await resp.write(f"data: {json.dumps({'seq': len(p['events']), 'type': 'exit', 'exit_code': code})}\n\n".encode())
        return resp

    async def proc_output(self, request: web.Request) -> web.Response:
        p = self.processes[int(request.match_info["pid"])]
        out = "".join(e["data"] for e in p["events"] if e["type"] == "stdout")
        err = "".join(e["data"] for e in p["events"] if e["type"] == "stderr")
        return web.json_response({"stdout": out, "stderr": err, "running": p["running"], "exit_code": p["exit_code"], "timed_out": False, "truncated": False})

    async def proc_stdin(self, request: web.Request) -> web.Response:
        p = self.processes[int(request.match_info["pid"])]
        body = await request.json()
        data = body.get("data") or base64.b64decode(body.get("data_base64", "")).decode()
        p["stdin"].append(data)
        return web.json_response({"bytes": len(data)})

    async def proc_signal(self, request: web.Request) -> web.Response:
        p = self.processes[int(request.match_info["pid"])]
        p["killed"] = True
        return web.json_response({})

    # -- files --------------------------------------------------------------------------------
    async def file_get(self, request: web.Request) -> web.StreamResponse:
        path = request.query["path"]
        if path not in self.files:
            return self.err(404, "not_found", f"no such file: {path}")
        data = bytes(self.files[path])
        return web.Response(body=data, content_type="application/octet-stream")

    async def file_put(self, request: web.Request) -> web.Response:
        path = request.query["path"]
        raw = await request.read()
        if request.headers.get("Content-Encoding") == "gzip" and raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)  # aiohttp usually decodes it already
        if "offset" in request.query:
            off = int(request.query["offset"])
            buf = self.files.setdefault(path, bytearray())
            if len(buf) < off + len(raw):
                buf.extend(b"\0" * (off + len(raw) - len(buf)))
            buf[off : off + len(raw)] = raw
        else:
            self.files[path] = bytearray(raw)
        return web.json_response({"path": path, "bytes": len(raw)})

    async def archive_put(self, request: web.Request) -> web.Response:
        base = request.query["path"].rstrip("/")
        raw = await request.read()
        n = 0
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:*") as tar:
            for m in tar.getmembers():
                if m.isfile():
                    f = tar.extractfile(m)
                    assert f is not None
                    self.files[f"{base}/{m.name}"] = bytearray(f.read())
                    n += 1
        return web.json_response({"path": base or "/", "files": n})

    async def archive_get(self, request: web.Request) -> web.Response:
        base = request.query["path"].rstrip("/")
        includes = request.query.getall("include", [])
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            for p, data in self.files.items():
                rel = p[len(base) + 1 :] if p.startswith(base + "/") else None
                if rel is None or (includes and rel not in includes):
                    continue
                info = tarfile.TarInfo(rel)
                info.size = len(data)
                tar.addfile(info, io.BytesIO(bytes(data)))
        return web.Response(body=buf.getvalue(), content_type="application/gzip")

    async def fs_list(self, request: web.Request) -> web.Response:
        d = request.query["path"].rstrip("/")
        entries = [{"name": p[len(d) + 1 :], "path": p, "is_dir": False, "size": len(v), "mode": "0o644", "mod_time": "t"} for p, v in self.files.items() if p.startswith(d + "/") and "/" not in p[len(d) + 1 :]]
        return web.json_response({"path": d, "entries": entries})

    async def fs_stat(self, request: web.Request) -> web.Response:
        p = request.query["path"]
        if p not in self.files:
            return self.err(404, "not_found", f"no such file or directory: {p}")
        return web.json_response({"exists": True, "name": p.rsplit("/", 1)[-1], "path": p, "is_dir": False, "size": len(self.files[p]), "mode": "0o644", "owner": "user", "group": "user", "mod_time": "t"})

    async def fs_search(self, request: web.Request) -> web.Response:
        import re

        body = await request.json()
        rx = re.compile(body["pattern"])
        matches = []
        base = body.get("path") or "/workspace"
        for p, data in self.files.items():
            if not (p == base or p.startswith(base.rstrip("/") + "/")):
                continue
            for i, line in enumerate(data.decode(errors="ignore").splitlines(), 1):
                if rx.search(line):
                    matches.append({"file": p, "line": i, "text": line})
        return web.json_response({"matches": matches, "count": len(matches)})

    async def fs_replace(self, request: web.Request) -> web.Response:
        import re

        body = await request.json()
        rx = re.compile(body["pattern"])
        files, total = [], 0
        base = body.get("path") or "/workspace"
        for p, data in list(self.files.items()):
            if not (p == base or p.startswith(base.rstrip("/") + "/")):
                continue
            new, n = rx.subn(body["replacement"], data.decode(errors="ignore"))
            if n:
                self.files[p] = bytearray(new.encode())
                files.append(p)
                total += n
        return web.json_response({"files_modified": files, "replacements": total})

    async def fs_find(self, request: web.Request) -> web.Response:
        import fnmatch

        body = await request.json()
        base = (body.get("path") or "/workspace").rstrip("/") + "/"
        paths = sorted(p for p in self.files if p.startswith(base) and fnmatch.fnmatch(p.rsplit("/", 1)[-1], body["name"]))
        return web.json_response({"paths": paths, "count": len(paths)})

    async def fs_watch(self, request: web.Request) -> web.StreamResponse:
        if request.query["path"].endswith("/missing"):
            return self.err(404, "not_found", "no such directory: " + request.query["path"])
        resp = web.StreamResponse(headers={"Content-Type": "text/event-stream"})
        await resp.prepare(request)
        await resp.write(b'data: {"type":"start"}\n\n')
        if request.query["path"].endswith("/broken"):
            await resp.write(b'data: {"type":"error","error":"directory removed"}\n\n')
            return resp
        for kind in ("create", "write", "remove"):
            await asyncio.sleep(0.02)
            await resp.write(f'data: {{"type":"{kind}","path":"{request.query["path"]}/a.txt"}}\n\n'.encode())
        await asyncio.sleep(0.05)
        return resp

    # -- code, desktop, terminal --------------------------------------------------------------
    async def code_run(self, request: web.Request) -> web.Response:
        body = await request.json()
        lang = body.get("language", "python")
        if lang == "r":
            return self.err(400, "language_unavailable", "R is not installed in this template")
        key = (body.get("context_id"), lang)
        code = body["code"]
        if "=" in code and "==" not in code:
            name, val = [x.strip() for x in code.split("=", 1)]
            self.ctx[f"{key}:{name}"] = val
            return web.json_response({"context_id": body.get("context_id"), "language": lang, "stdout": "", "stderr": "", "result": None, "error": None, "results": []})
        if code == "1/0":
            return web.json_response({"stdout": "", "stderr": "", "result": None, "error": "Traceback...\nZeroDivisionError: division by zero", "results": []})
        if code == "chart":
            png = base64.b64encode(b"\x89PNG\r\n\x1a\nfake").decode()
            chart = {"type": "superchart", "title": "Sales", "elements": [
                {"type": "line", "title": "Trend", "x_label": "Year", "y_label": "Revenue (USD)", "y_unit": "USD", "x_scale": "linear",
                 "elements": [{"label": "eu", "points": [[2024, 1.0], [2025, 2.5]]}]},
                {"type": "bar", "title": None, "elements": [{"label": "a", "group": "q1", "value": 3.0}], "orientation": "horizontal"}]}
            return web.json_response({"stdout": "", "stderr": "", "result": None, "error": None, "results": [{"type": "image/png", "data": png, "is_main_result": True, "chart": chart}]})
        return web.json_response({"context_id": body.get("context_id"), "language": lang, "stdout": "", "stderr": "", "result": self.ctx.get(f"{key}:{code}", code), "error": None, "results": [], "duration_ms": 3})

    async def screenshot(self, request: web.Request) -> web.Response:
        return web.Response(body=b"\x89PNG\r\n\x1a\nscreen", content_type="image/png")

    async def screen(self, request: web.Request) -> web.Response:
        return web.json_response({"width": 1280, "height": 800})

    async def terminal(self, request: web.Request) -> web.WebSocketResponse:
        ws = web.WebSocketResponse()
        await ws.prepare(request)
        await ws.send_bytes(b"$ ")
        async for msg in ws:
            if msg.type == WSMsgType.BINARY:
                text = msg.data.decode()
                if text.strip() == "exit":
                    await ws.send_str(json.dumps({"type": "exit", "exit_code": 0}))
                    await ws.close()
                    break
                await ws.send_bytes(f"out:{text}".encode())
            elif msg.type == WSMsgType.TEXT:
                ctrl = json.loads(msg.data)
                if ctrl.get("type") == "resize":
                    await ws.send_bytes(f"resized {ctrl['cols']}x{ctrl['rows']}".encode())
        return ws

    async def lsp(self, request: web.Request) -> web.StreamResponse:
        """A tiny language server: one JSON-RPC message per text frame, like the real bridge."""
        if request.query.get("language") == "cobol":
            return self.err(400, "language_unavailable", "cobol-ls is not installed in this sandbox")
        ws = web.WebSocketResponse()
        await ws.prepare(request)
        root = request.query.get("root", "/workspace")
        loc = {"uri": f"file://{root}/app.py", "range": {"start": {"line": 0, "character": 4}, "end": {"line": 0, "character": 9}}}
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                continue
            m = json.loads(msg.data)
            method, rid = m.get("method"), m.get("id")
            if method is None:  # the client's reply to our workspace/configuration request
                self.lsp_client_replies.append(m)
                continue
            if method == "textDocument/didOpen":
                uri = m["params"]["textDocument"]["uri"]
                self.lsp_opened.append(m["params"]["textDocument"])
                await ws.send_str(json.dumps({"jsonrpc": "2.0", "id": "cfg-1", "method": "workspace/configuration", "params": {"items": [{"section": "pylsp"}]}}))
                await ws.send_str(json.dumps({"jsonrpc": "2.0", "method": "textDocument/publishDiagnostics", "params": {"uri": uri, "diagnostics": [
                    {"range": {"start": {"line": 2, "character": 0}, "end": {"line": 2, "character": 3}}, "severity": 2, "message": "unused import", "source": "pyflakes"}]}}))
                continue
            if rid is None:
                continue
            result: Any = None
            if method == "initialize":
                result = {"capabilities": {"completionProvider": {}, "documentSymbolProvider": True}, "root": m["params"]["rootUri"]}
            elif method == "textDocument/completion":
                pos = m["params"]["position"]
                result = {"isIncomplete": False, "items": [{"label": "greet", "kind": 3, "detail": f"at {pos['line']}:{pos['character']}"}, {"label": "GREETING", "kind": 21}]}
            elif method == "textDocument/documentSymbol":
                result = [{"name": "Greeter", "kind": 5, "range": loc["range"], "selectionRange": loc["range"],
                           "children": [{"name": "hello", "kind": 6, "range": loc["range"], "selectionRange": loc["range"]}]}]
            elif method == "workspace/symbol":
                result = [{"name": "greet", "kind": 12, "location": loc}]
            elif method == "textDocument/hover":
                result = {"contents": {"kind": "markdown", "value": "def greet(name: str) -> str"}}
            elif method == "textDocument/definition":
                result = [{"targetUri": loc["uri"], "targetRange": loc["range"], "targetSelectionRange": loc["range"]}]
            elif method == "textDocument/references":
                result = [loc, loc]
            elif method == "boom":
                await ws.send_str(json.dumps({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "method not found"}}))
                continue
            await ws.send_str(json.dumps({"jsonrpc": "2.0", "id": rid, "result": result}))
            if method == "shutdown":
                await ws.close()
                break
        return ws

    # -- images and volumes -------------------------------------------------------------------
    async def image_build(self, request: web.Request) -> web.Response:
        body = await request.json()
        if body.get("async"):
            return web.json_response({"image_id": "img_1", "status": "building"}, status=202)
        return web.json_response({"image_id": "img_1", "status": "ready", "template_id": "tpl_1"})

    async def image_logs(self, request: web.Request) -> web.StreamResponse:
        resp = web.StreamResponse(headers={"Content-Type": "text/event-stream"})
        await resp.prepare(request)
        for line in ("Step 1/2: apt-get install ffmpeg", "Step 2/2: pip install pandas"):
            await resp.write(f"data: {json.dumps({'type': 'log', 'line': line})}\n\n".encode())
        await resp.write(b'data: {"type":"done","status":"ready","template_id":"tpl_1"}\n\n')
        return resp

    async def image_get(self, request: web.Request) -> web.Response:
        return web.json_response({"id": request.match_info["image_id"], "status": "ready", "template_id": "tpl_1"})

    async def volumes(self, request: web.Request) -> web.Response:
        return web.json_response({"volumes": [{"id": "vol_1", "name": "data", "size_mb": 64, "created_at": time.time()}]})
