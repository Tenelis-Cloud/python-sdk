"""09 — Private Tenant Mesh & Persistent Process Sessions.

Demonstrates:
  - Running a background HTTP + TCP service inside a persistent process session
  - Talking to that service over the tenant-isolated Private Mesh (`client.mesh.proxy` & `client.mesh.connect`)
  - Sharing local sockets across multiple process sessions inside the same microVM

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/09_private_mesh_and_sessions.py
"""

import json
import time
import uuid

from tenelis import Tenelis

SERVER_SCRIPT = """
import http.server, json, socket, threading

hits = 0

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_GET(self):
        global hits
        hits += 1
        body = json.dumps({"path": self.path, "hits": hits}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def tcp_echo():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", 18081))
    s.listen(8)
    while True:
        c, _ = s.accept()
        c.sendall(b"ECHO:" + c.recv(1024))
        c.close()

threading.Thread(target=tcp_echo, daemon=True).start()
http.server.ThreadingHTTPServer(("0.0.0.0", 18080), Handler).serve_forever()
"""


def main() -> None:
    client = Tenelis()
    peer_name = f"api-peer-{uuid.uuid4().hex[:6]}"

    with client.sandbox("agent-4g").timeout(240).start() as sbx:
        sbx.set_mesh(name=peer_name, exposed_ports=[18080, 18081], enabled=True)
        sbx.write("/workspace/server.py", SERVER_SCRIPT)

        # Start server in persistent Session 1
        sbx.sessions.create("server")
        sbx.sessions.exec("server", "python3 /workspace/server.py", async_mode=True)
        time.sleep(1.0)

        # 1. Call the sandbox's HTTP server via Private Mesh HTTP proxy
        r1 = json.loads(client.mesh.proxy(peer_name, 18080, "health").decode())
        print("Mesh HTTP proxy response:", r1)

        # 2. Send raw TCP payload via Private Mesh TCP connect
        tcp = client.mesh.connect(peer_name, 18081, payload_text="hello-mesh")
        print("Mesh TCP connect response:", tcp)

        # 3. Call the same server from Session 2 inside the VM (shared connection)
        sbx.sessions.create("client")
        out = sbx.sessions.exec(
            "client",
            'python3 -c \'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:18080/internal").read().decode())\'',
            async_mode=False,
        )
        print("Cross-session response:", out)
        print("Mesh DNS entry:", client.mesh.dns(peer_name))


if __name__ == "__main__":
    main()
