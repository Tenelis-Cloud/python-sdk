"""06 — Zero-Secret Credential Broker & Human-in-the-Loop (HITL) Approvals.

Demonstrates:
  - Injecting an API secret at TLS egress so the real secret NEVER enters the microVM
  - Automatic secret scrubbing from HTTP responses
  - Blocking non-allowlisted domains
  - Pausing sensitive egress requests for Human-in-the-Loop approval

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/06_zero_secret_broker_and_hitl.py
"""

import threading
import time

from tenelis import Tenelis


def main() -> None:
    client = Tenelis()
    fake_secret = "tenelis_demo_secret_987654321"

    # 1. Zero-secret injection + domain allowlist + response scrubbing
    with (
        client.sandbox("agent-4g")
        .timeout(180)
        .allow_domains("postman-echo.com")
        .with_secret(
            "demo-api",
            domain="postman-echo.com",
            header="X-Demo-Token",
            value=fake_secret,
            prefix="Bearer ",
        )
        .start()
    ) as sbx:
        # Secret never exists inside VM environment
        env_out = sbx.run("env", check=True).stdout
        assert fake_secret not in env_out, "secret must never be inside VM env"

        # Broker injects X-Demo-Token on egress and scrubs it from any echoed response
        echo = sbx.run("curl -sS https://postman-echo.com/headers", check=True).stdout
        assert fake_secret not in echo, "broker must scrub secret from response body"
        assert "x-demo-token" in echo.lower()
        print("Zero-secret injection + scrubbing verified!")

        # Non-allowlisted domain is blocked
        blocked = sbx.run("curl -sS --max-time 8 https://example.com")
        print("Blocked non-allowlisted domain exit_code:", blocked.exit_code)

    # 2. Human-in-the-Loop (HITL) egress approval
    with (
        client.sandbox("agent-4g")
        .timeout(180)
        .allow_domains("postman-echo.com")
        .with_approval_domains("postman-echo.com")
        .start()
    ) as sbx:
        holder: dict = {}

        def make_gated_call() -> None:
            holder["res"] = sbx.run("curl -sS --max-time 25 https://postman-echo.com/get?hitl=approved")

        t = threading.Thread(target=make_gated_call, daemon=True)
        t.start()

        # Poll for the pending HITL approval and approve it
        approved = False
        for _ in range(30):
            pending = sbx.approvals(status="pending")
            if pending:
                apr_id = pending[0]["id"]
                print("Approving pending HITL request:", apr_id)
                client.approvals.approve(apr_id, reason="Approved by example 02")
                approved = True
                break
            time.sleep(0.5)

        t.join(timeout=30)
        assert approved, "expected pending HITL approval"
        assert "approved" in holder["res"].stdout
        print("HITL approved call succeeded:", holder["res"].ok)


if __name__ == "__main__":
    main()
