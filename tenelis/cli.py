#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request

from ._sync.sandbox import Sandbox
from ._transport_base import USER_AGENT as _DEFAULT_UA
from ._utils import SecretRule, VolumeMount
from .toolbox import run_ssh_ws_proxy, run_tcp_ws_proxy

_USER_AGENT = os.environ.get("TENELIS_USER_AGENT") or _DEFAULT_UA


def _api_url(args) -> str:
    return (args.api_url or os.environ.get("TENELIS_API_URL") or "https://api.tenelis.com").rstrip("/")


def _api_key(args) -> str:
    return args.api_key or os.environ.get("TENELIS_API_KEY") or ""


def _gw_get(url: str, api_key: str = ""):
    hdrs = {"User-Agent": _USER_AGENT}
    if api_key:
        hdrs["X-API-Key"] = api_key
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="tenelis-sandbox", description="Tenelis sandbox CLI")
    ap.add_argument("--api-url", help="Gateway API URL (default: https://api.tenelis.com)")
    ap.add_argument("--api-key", help="API key (default: $TENELIS_API_KEY)")
    sub = ap.add_subparsers(dest="cmd", required=True)


    p_create = sub.add_parser("create", help="Create a sandbox (with optional C9 egress policy & C7 volumes)")
    p_create.add_argument("--template", default="agent-4g")
    p_create.add_argument("--timeout", type=int, default=300)
    p_create.add_argument("--allow-domain", action="append", default=[], help="Allowlisted egress domain (repeatable)")
    p_create.add_argument("--call-budget", type=int, default=0, help="Hard call budget (0=unlimited)")
    p_create.add_argument("--secret", action="append", default=[], help="name:domain:header:value")
    p_create.add_argument("--volume", action="append", default=[], help="vol_id:/mount/path[:ro]")
    p_create.add_argument("--idempotency-key", default=None)

    p_exec = sub.add_parser("exec", help="Run a command in a sandbox")
    p_exec.add_argument("sandbox_id")
    p_exec.add_argument("command", nargs=argparse.REMAINDER)

    p_shell = sub.add_parser("shell", help="Open an interactive terminal in a sandbox (Ctrl+] to detach)")
    p_shell.add_argument("sandbox_id")
    p_shell.add_argument("--cwd", default=None)

    p_pause = sub.add_parser("pause", help="Pause a sandbox keeping memory")
    p_pause.add_argument("sandbox_id")

    p_resume = sub.add_parser("resume", help="Resume a paused sandbox")
    p_resume.add_argument("sandbox_id")

    p_pol = sub.add_parser("policy", help="Inspect sandbox broker policy & budget usage")
    p_pol.add_argument("sandbox_id")

    p_awake = sub.add_parser("awake", help="Show why a sandbox is awake and its live cost")
    p_awake.add_argument("sandbox_id")

    sub.add_parser("spend", help="Show live spend meter, burn rate, and hard cap")

    p_rev = sub.add_parser("revoke", help="Instantly revoke credentials & sever active egress connections")
    p_rev.add_argument("sandbox_id")

    p_aud = sub.add_parser("audit", help="Verify, query (ClickHouse), or export C14 forensic audit ledger")
    p_aud.add_argument("--sandbox-id", default=None)
    p_aud.add_argument("--kind", default=None)
    p_aud.add_argument("--host", default=None)
    p_aud.add_argument("--verify", action="store_true")
    p_aud.add_argument("--query", action="store_true", help="Query indexed ClickHouse audit store")
    p_aud.add_argument("--limit", type=int, default=50)

    p_vol = sub.add_parser("volume", help="Manage C7 persistent volumes & offline files")
    vol_sub = p_vol.add_subparsers(dest="vol_cmd", required=True)
    pv_create = vol_sub.add_parser("create")
    pv_create.add_argument("--name", default="")
    pv_create.add_argument("--size-mb", type=int, default=2048)
    vol_sub.add_parser("list")
    pv_get = vol_sub.add_parser("get")
    pv_get.add_argument("volume_id")
    pv_up = vol_sub.add_parser("upload")
    pv_up.add_argument("volume_id")
    pv_up.add_argument("local_file")
    pv_up.add_argument("remote_path")
    pv_dl = vol_sub.add_parser("download")
    pv_dl.add_argument("volume_id")
    pv_dl.add_argument("remote_path")
    pv_dl.add_argument("-o", "--output", default="-")
    pv_exp = vol_sub.add_parser("export")
    pv_exp.add_argument("volume_id")
    pv_exp.add_argument("-o", "--output", required=True)
    pv_del = vol_sub.add_parser("delete")
    pv_del.add_argument("volume_id")

    p_ssh = sub.add_parser("ssh", help="Mint short-lived SSH token & print ready-to-use OpenSSH / VS Code config")
    p_ssh.add_argument("sandbox_id")
    p_ssh.add_argument("--expires-in-minutes", type=int, default=60)

    p_sshp = sub.add_parser("ssh-proxy", help="OpenSSH ProxyCommand stdio<->WSS bridge (Cloudflare-cloaked)")
    p_sshp.add_argument("ws_url", nargs="?", default="wss://api.tenelis.com/v1/ssh/ws")

    p_tcpp = sub.add_parser("tcp-proxy", help="Forward local TCP port over Cloudflare-cloaked WSS to a sandbox port")
    p_tcpp.add_argument("local_port", type=int)
    p_tcpp.add_argument("ws_url")
    p_tcpp.add_argument("--bind", default="127.0.0.1")

    p_kill = sub.add_parser("kill", help="Delete sandbox and clean up broker policy")
    p_kill.add_argument("sandbox_id")

    args = ap.parse_args(argv)
    url = _api_url(args)
    key = _api_key(args)

    if args.cmd == "create":
        secrets = []
        for raw in args.secret:
            parts = raw.split(":", 3)
            if len(parts) != 4:
                print(f"invalid --secret format (want name:domain:header:value): {raw}", file=sys.stderr)
                return 2
            secrets.append(SecretRule(name=parts[0], domain=parts[1], header=parts[2], value=parts[3]))
        vols = []
        for raw in args.volume:
            parts = raw.split(":")
            if len(parts) < 2:
                print(f"invalid --volume format (want vol_id:/mount/path[:ro]): {raw}", file=sys.stderr)
                return 2
            vols.append(VolumeMount(volume_id=parts[0], mount_path=parts[1], read_only=(len(parts) > 2 and parts[2] == "ro")))
        sbx = Sandbox.create(
            template=args.template,
            timeout=args.timeout,
            allowed_domains=args.allow_domain or None,
            call_budget=args.call_budget,
            secrets=secrets or None,
            volumes=vols or None,
            idempotency_key=args.idempotency_key,
            api_url=url,
            api_key=key,
        )
        print(json.dumps({"sandbox_id": sbx.sandbox_id, "template": args.template}, indent=2))
        return 0

    if args.cmd == "exec":
        cmd_str = " ".join(args.command).lstrip("- ")
        sbx = Sandbox.connect(args.sandbox_id, api_url=url, api_key=key)
        # Stream output live; exit with the command's exit code.
        res = sbx.run(
            cmd_str,
            timeout=None,
            on_stdout=lambda s: (sys.stdout.write(s), sys.stdout.flush()),
            on_stderr=lambda s: (sys.stderr.write(s), sys.stderr.flush()),
        )
        return res.exit_code

    if args.cmd == "shell":
        sbx = Sandbox.connect(args.sandbox_id, api_url=url, api_key=key)
        with sbx.pty.create(cwd=args.cwd) as term:
            return int(term.interact())  # type: ignore[attr-defined]

    if args.cmd == "pause":
        sbx = Sandbox.connect(args.sandbox_id, api_url=url, api_key=key)
        sbx.pause()
        print(json.dumps({"sandbox_id": args.sandbox_id, "status": "paused"}))
        return 0

    if args.cmd == "resume":
        sbx = Sandbox.connect(args.sandbox_id, api_url=url, api_key=key)
        print(json.dumps({"sandbox_id": sbx.sandbox_id, "status": "running"}))
        return 0

    if args.cmd == "policy":
        print(json.dumps(_gw_get(f"{url}/v1/sandboxes/{args.sandbox_id}/policy", key), indent=2))
        return 0

    if args.cmd == "awake":
        print(json.dumps(_gw_get(f"{url}/v1/sandboxes/{args.sandbox_id}/awake", key), indent=2))
        return 0

    if args.cmd == "spend":
        print(json.dumps(_gw_get(f"{url}/v1/billing/spend", key), indent=2))
        return 0

    if args.cmd == "revoke":
        req = urllib.request.Request(
            f"{url}/v1/sandboxes/{args.sandbox_id}/revoke",
            method="POST",
            headers={"X-API-Key": key, "User-Agent": _USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(resp.read().decode())
        return 0

    if args.cmd == "audit":
        if args.verify:
            print(json.dumps(_gw_get(f"{url}/v1/audit/verify", key), indent=2))
        elif args.query:
            rows = Sandbox.query_audit(
                sandbox_id=args.sandbox_id,
                kind=args.kind,
                host=args.host,
                limit=args.limit,
                api_url=url,
                api_key=key,
            )
            print(json.dumps(rows, indent=2))
        else:
            q = f"?limit={args.limit}" + (f"&sandbox_id={args.sandbox_id}" if args.sandbox_id else "")
            print(json.dumps(_gw_get(f"{url}/v1/audit/export{q}", key), indent=2))
        return 0

    if args.cmd == "volume":
        if args.vol_cmd == "create":
            print(json.dumps(Sandbox.create_volume(args.name, size_mb=args.size_mb, api_url=url, api_key=key), indent=2))
        elif args.vol_cmd == "list":
            print(json.dumps(Sandbox.list_volumes(api_url=url, api_key=key), indent=2))
        elif args.vol_cmd == "get":
            print(json.dumps(Sandbox.get_volume(args.volume_id, api_url=url, api_key=key), indent=2))
        elif args.vol_cmd == "upload":
            with open(args.local_file, "rb") as f:
                data = f.read()
            print(json.dumps(Sandbox.upload_volume_file(args.volume_id, args.remote_path, data, api_url=url, api_key=key), indent=2))
        elif args.vol_cmd == "download":
            data = Sandbox.download_volume_file(args.volume_id, args.remote_path, api_url=url, api_key=key)
            if args.output == "-":
                sys.stdout.buffer.write(data)
            else:
                with open(args.output, "wb") as f:
                    f.write(data)
        elif args.vol_cmd == "export":
            data = Sandbox.export_volume(args.volume_id, api_url=url, api_key=key)
            with open(args.output, "wb") as f:
                f.write(data)
            print(json.dumps({"volume_id": args.volume_id, "output": args.output, "bytes": len(data)}))
        elif args.vol_cmd == "delete":
            print(json.dumps(Sandbox.delete_volume(args.volume_id, api_url=url, api_key=key), indent=2))
        return 0

    if args.cmd == "ssh-proxy":
        return run_ssh_ws_proxy(args.ws_url)

    if args.cmd == "tcp-proxy":
        return run_tcp_ws_proxy(args.local_port, args.ws_url, bind_host=args.bind)

    if args.cmd == "ssh":
        req = urllib.request.Request(
            f"{url}/v1/sandboxes/{args.sandbox_id}/ssh",
            data=json.dumps({"expires_in_minutes": args.expires_in_minutes}).encode(),
            method="POST",
            headers={"X-API-Key": key, "Content-Type": "application/json", "User-Agent": _USER_AGENT},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(json.dumps(json.loads(resp.read().decode()), indent=2))
        return 0

    if args.cmd == "kill":
        sbx = Sandbox.connect(args.sandbox_id, api_url=url, api_key=key)
        sbx.kill()
        print(json.dumps({"sandbox_id": args.sandbox_id, "status": "deleted"}))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
