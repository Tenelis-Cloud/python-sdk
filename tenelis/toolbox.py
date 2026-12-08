from __future__ import annotations

import base64
import os
import select
import socket
import ssl
import struct
import sys
import urllib.parse
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Image:
    """Fluent declarative image builder (24h content-addressed cache on Tenelis)."""

    base_template: str = "agent-4g"
    name: str = ""
    from_registry_ref: str = ""
    registry_username: str = ""
    registry_password: str = ""
    apt: List[str] = field(default_factory=list)
    pip: List[str] = field(default_factory=list)
    npm: List[str] = field(default_factory=list)
    commands: List[str] = field(default_factory=list)
    env_vars: Dict[str, str] = field(default_factory=dict)
    work_dir: str = "/workspace"
    ttl_hours: int = 24

    @classmethod
    def base(cls, template: str = "agent-4g", *, name: str = "") -> "Image":
        return cls(base_template=template, name=name)

    @classmethod
    def from_registry(cls, image_ref: str, *, username: str = "", password: str = "", name: str = "") -> "Image":
        """Pull an arbitrary Docker Hub / GHCR / private OCI registry image into a Firecracker template."""
        return cls(from_registry_ref=image_ref, registry_username=username, registry_password=password, name=name or image_ref)

    def apt_install(self, *packages: str) -> "Image":
        self.apt.extend(packages)
        return self

    def pip_install(self, *packages: str) -> "Image":
        self.pip.extend(packages)
        return self

    def npm_install(self, *packages: str) -> "Image":
        self.npm.extend(packages)
        return self

    def run(self, command: str) -> "Image":
        self.commands.append(command)
        return self

    def env(self, key: str, value: str) -> "Image":
        self.env_vars[key] = value
        return self

    def workdir(self, path: str) -> "Image":
        self.work_dir = path
        return self

    def to_dict(self) -> Dict[str, Any]:
        d: Dict[str, Any] = {
            "name": self.name,
            "base": self.base_template,
            "apt": list(self.apt),
            "pip": list(self.pip),
            "npm": list(self.npm),
            "run": list(self.commands),
            "env": dict(self.env_vars),
            "workdir": self.work_dir,
            "ttl_hours": self.ttl_hours,
        }
        if self.from_registry_ref:
            d["from_registry"] = self.from_registry_ref
            if self.registry_username:
                d["registry_auth"] = {"username": self.registry_username, "password": self.registry_password}
        return d


# -----------------------------------------------------------------------------

def _ws_send_frame(sock: socket.socket, opcode: int, payload: bytes) -> None:
    mask = os.urandom(4)
    n = len(payload)
    hdr = bytearray([0x80 | (opcode & 0x0F)])
    if n < 126:
        hdr.append(0x80 | n)
    elif n < 65536:
        hdr.append(0x80 | 126)
        hdr.extend(struct.pack("!H", n))
    else:
        hdr.append(0x80 | 127)
        hdr.extend(struct.pack("!Q", n))
    hdr.extend(mask)
    masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
    sock.sendall(bytes(hdr) + masked)


def _recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise EOFError("websocket closed")
        buf.extend(chunk)
    return bytes(buf)


def _ws_recv_frame(buf: bytearray, sock: socket.socket) -> tuple[int, bytes]:
    def take(n: int) -> bytes:
        while len(buf) < n:
            chunk = sock.recv(16384)
            if not chunk:
                raise EOFError("websocket closed")
            buf.extend(chunk)
        out = bytes(buf[:n])
        del buf[:n]
        return out

    b1, b2 = take(2)
    opcode = b1 & 0x0F
    masked = bool(b2 & 0x80)
    n = b2 & 0x7F
    if n == 126:
        n = struct.unpack("!H", take(2))[0]
    elif n == 127:
        n = struct.unpack("!Q", take(8))[0]
    mask = take(4) if masked else b""
    data = take(n) if n else b""
    if masked:
        data = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
    return opcode, data


def run_ssh_ws_proxy(ws_url: str) -> int:
    u = urllib.parse.urlparse(ws_url)
    use_tls = u.scheme == "wss"
    host = u.hostname or "api.tenelis.com"
    port = u.port or (443 if use_tls else 80)
    path = (u.path or "/v1/ssh/ws") + (f"?{u.query}" if u.query else "")

    raw_sock = socket.create_connection((host, port), timeout=15)
    sock: socket.socket = ssl.create_default_context().wrap_socket(raw_sock, server_hostname=host) if use_tls else raw_sock

    ws_key = base64.b64encode(os.urandom(16)).decode()
    req = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}\r\n"
        f"Upgrade: websocket\r\n"
        f"Connection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {ws_key}\r\n"
        f"Sec-WebSocket-Version: 13\r\n"
        f"User-Agent: tenelis-ssh-proxy/1.0\r\n\r\n"
    )
    sock.sendall(req.encode())

    # Read HTTP upgrade response headers, preserving any trailing WebSocket frame bytes!
    hdr_buf = b""
    while b"\r\n\r\n" not in hdr_buf:
        chunk = sock.recv(4096)
        if not chunk:
            return 1
        hdr_buf += chunk
    head, extra = hdr_buf.split(b"\r\n\r\n", 1)
    if b"101" not in head.splitlines()[0]:
        sys.stderr.write(f"WebSocket upgrade failed: {head.decode(errors='replace')}\n")
        return 1

    rx_buf = bytearray(extra)
    sock.settimeout(None)
    stdin_fd = sys.stdin.fileno()
    stdout_fd = sys.stdout.fileno()
    try:
        while True:
            # Drain any already-buffered TLS/WebSocket bytes before blocking in select()
            while rx_buf or (isinstance(sock, ssl.SSLSocket) and sock.pending() > 0):
                op, payload = _ws_recv_frame(rx_buf, sock)
                if op in (0x1, 0x2) and payload:
                    os.write(stdout_fd, payload)
                elif op == 0x9:
                    _ws_send_frame(sock, 0xA, payload)
                elif op == 0x8:
                    return 0

            rlist, _, _ = select.select([sock, stdin_fd], [], [])
            if stdin_fd in rlist:
                data = os.read(stdin_fd, 16384)
                if not data:
                    _ws_send_frame(sock, 0x8, b"")
                    break
                _ws_send_frame(sock, 0x2, data)
            if sock in rlist:
                op, payload = _ws_recv_frame(rx_buf, sock)
                if op in (0x1, 0x2) and payload:
                    os.write(stdout_fd, payload)
                elif op == 0x9:
                    _ws_send_frame(sock, 0xA, payload)
                elif op == 0x8:
                    break
    except (EOFError, BrokenPipeError, OSError):
        pass
    finally:
        sock.close()
    return 0


def run_tcp_ws_proxy(local_port: int, ws_url: str, bind_host: str = "127.0.0.1") -> int:
    """Bind a local TCP port and forward every accepted TCP connection over Cloudflare-cloaked WSS to the sandbox."""
    import threading

    def handle_client(client_sock: socket.socket) -> None:
        u = urllib.parse.urlparse(ws_url)
        use_tls = u.scheme == "wss"
        host = u.hostname or "api.tenelis.com"
        port = u.port or (443 if use_tls else 80)
        path = (u.path or "/v1/tunnels/ws") + (f"?{u.query}" if u.query else "")
        ws_sock: Optional[socket.socket] = None
        try:
            raw_sock = socket.create_connection((host, port), timeout=15)
            ws_sock = ssl.create_default_context().wrap_socket(raw_sock, server_hostname=host) if use_tls else raw_sock
            ws_key = base64.b64encode(os.urandom(16)).decode()
            req = (
                f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\n"
                f"Connection: Upgrade\r\nSec-WebSocket-Key: {ws_key}\r\nSec-WebSocket-Version: 13\r\n"
                f"User-Agent: tenelis-tcp-proxy/1.0\r\n\r\n"
            )
            ws_sock.sendall(req.encode())
            hdr_buf = b""
            while b"\r\n\r\n" not in hdr_buf:
                chunk = ws_sock.recv(4096)
                if not chunk:
                    return
                hdr_buf += chunk
            head, extra = hdr_buf.split(b"\r\n\r\n", 1)
            if b"101" not in head.splitlines()[0]:
                return
            rx_buf = bytearray(extra)
            ws_sock.settimeout(None)
            while True:
                while rx_buf or (isinstance(ws_sock, ssl.SSLSocket) and ws_sock.pending() > 0):
                    op, payload = _ws_recv_frame(rx_buf, ws_sock)
                    if op in (0x1, 0x2) and payload:
                        client_sock.sendall(payload)
                    elif op == 0x9:
                        _ws_send_frame(ws_sock, 0xA, payload)
                    elif op == 0x8:
                        return
                rlist, _, _ = select.select([ws_sock, client_sock], [], [])
                if client_sock in rlist:
                    data = client_sock.recv(16384)
                    if not data:
                        _ws_send_frame(ws_sock, 0x8, b"")
                        break
                    _ws_send_frame(ws_sock, 0x2, data)
                if ws_sock in rlist:
                    op, payload = _ws_recv_frame(rx_buf, ws_sock)
                    if op in (0x1, 0x2) and payload:
                        client_sock.sendall(payload)
                    elif op == 0x9:
                        _ws_send_frame(ws_sock, 0xA, payload)
                    elif op == 0x8:
                        break
        except Exception:
            pass
        finally:
            try:
                client_sock.close()
            except Exception:
                pass
            if ws_sock is not None:
                try:
                    ws_sock.close()
                except Exception:
                    pass

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((bind_host, local_port))
    srv.listen(32)
    sys.stderr.write(f"Tenelis TCP tunnel listening on {bind_host}:{local_port} -> {ws_url}\n")
    sys.stderr.flush()
    try:
        while True:
            conn, _ = srv.accept()
            threading.Thread(target=handle_client, args=(conn,), daemon=True).start()
    except KeyboardInterrupt:
        return 0
    finally:
        srv.close()
