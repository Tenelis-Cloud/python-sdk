"""05 — Fluent client: build a sandbox step by step, run code with state, and stream output.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/05_fluent_client_and_streaming.py
"""

from tenelis import Tenelis


def main() -> None:
    client = Tenelis()  # reads TENELIS_API_KEY (+ optional TENELIS_API_URL)

    print("Authenticated as:", client.platform.whoami().get("role"))
    print("Available templates:", [t["id"] for t in client.platform.templates()[:6]])

    with (
        client.sandbox("agent-4g")
        .timeout(180)
        .env(APP_ENV="quickstart")
        .metadata(example="05_fluent_client")
        .start()
    ) as sbx:
        print("Started sandbox:", sbx.sandbox_id)

        # Write & read files directly
        sbx.write("/workspace/hello.py", 'import os\nprint("Hello from", os.environ["APP_ENV"])\n')
        print("File contents:\n", sbx.read("/workspace/hello.py").strip())

        # Run a shell command with ergonomic ExecResult
        res = sbx.run("python3 /workspace/hello.py", check=True)
        print("Shell stdout:", res.stdout.strip())

        # Stateful Python code interpreter (variables persist across calls)
        r1 = sbx.run_code("total = sum(range(1, 101))\nprint(total)")
        print("Code interpreter run 1:", r1.stdout.strip())

        r2 = sbx.run_code("total * 2")  # same context: `total` is still defined
        print("Code interpreter run 2:", r2.result)

        # Live streaming stdout via SSE
        print("Streaming exec:")
        for ev in sbx.exec_stream("for i in 1 2 3; do echo tick-$i; sleep 0.2; done"):
            if ev.get("type") == "stdout" or ev.get("stdout") or ev.get("data"):
                print(" ", (ev.get("data") or ev.get("stdout") or ev).strip() if isinstance(ev.get("data") or ev.get("stdout"), str) else ev)


if __name__ == "__main__":
    main()
