"""Exhaustive live end-to-end test suite exercising EVERY Tenelis Python SDK API against real infrastructure.

Run with:
    TENELIS_LIVE_TEST=1 TENELIS_API_URL=https://api.tenelis.com TENELIS_API_KEY=... \
        python3 -m unittest SDK/python/tests/test_live_e2e.py -v
"""

from __future__ import annotations

import base64
import concurrent.futures
import hashlib
import io
import json
import os
import socket
import ssl
import struct
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
import uuid

LIVE_ENABLED = os.environ.get("TENELIS_LIVE_TEST") == "1"
API_URL = os.environ.get("TENELIS_API_URL", "https://api.tenelis.com").rstrip("/")
API_KEY = os.environ.get("TENELIS_API_KEY") or ""

if LIVE_ENABLED:
    from tenelis import cli as sdk_cli
    from tenelis._compat import _http_json
    from tenelis import (
        CloudBucketMount,
        Cron,
        Dict,
        Image,
        Queue,
        QueueDepthAutoscaler,
        SecretRule,
        TenelisApp,
        TenelisDeepAgentSandbox,
        TenelisError,
        Sandbox,
        VolumeMount,
        tenelis_chat_model,
        tenelis_deep_agent,
        tenelis_langchain_tools,
        tenelis_langgraph_tools,
    )


def _uid(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def _safe_cleanup(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except Exception:
        pass


@unittest.skipUnless(LIVE_ENABLED and bool(API_KEY), "Set TENELIS_LIVE_TEST=1 and TENELIS_API_KEY to run live E2E tests")
class TestLiveTenelisPythonSDK(unittest.TestCase):
    maxDiff = None

    # ------------------------------------------------------------------
    # Suite 01: Platform Discovery, Identity, Account, Signup & RBAC Keys
    # ------------------------------------------------------------------
    def test_01_platform_discovery_and_rbac_keys(self):
        who = Sandbox.whoami()
        self.assertIn("role", who)

        regions = Sandbox.regions()
        self.assertIsInstance(regions, list)
        self.assertGreaterEqual(len(regions), 1)

        templates = Sandbox.list_templates()
        tmpl_ids = [t.get("id") or t.get("name") for t in templates]
        self.assertIn("agent-4g", tmpl_ids)

        acct = Sandbox.account()
        self.assertIsInstance(acct, dict)

        usage = Sandbox.account_usage()
        self.assertIsInstance(usage, dict)

        cma = Sandbox.claude_managed_agents_config(
            template="claude-agent",
            allowed_domains=["api.anthropic.com"],
            concurrency=2,
            timeout=600,
        )
        self.assertIsInstance(cma, dict)

        # Agentic signup endpoint
        signup_res = Sandbox.signup(f"{_uid('e2e')}@example.invalid", name="E2E Tester", api_url=API_URL)
        self.assertIsInstance(signup_res, dict)

        # RBAC: API keys are issued only by the console. Provide console-created keys for the
        # test project via TENELIS_TEST_READONLY_KEY / TENELIS_TEST_RUNNER_KEY to run these checks.
        ro_key = os.environ.get("TENELIS_TEST_READONLY_KEY")
        runner_key = os.environ.get("TENELIS_TEST_RUNNER_KEY")
        if ro_key and runner_key:
            ro_who = Sandbox.whoami(api_key=ro_key)
            self.assertEqual(ro_who["role"], "readonly")
            with self.assertRaises(Exception) as ro_err:
                Sandbox.create(template="agent-4g", timeout=60, api_key=ro_key)
            self.assertIn("403", str(ro_err.exception))
            runner_who = Sandbox.whoami(api_key=runner_key)
            self.assertEqual(runner_who["role"], "runner")
        # The API itself can no longer mint keys.
        with self.assertRaises(TenelisError) as no_mint:
            _http_json("POST", f"{API_URL}/v1/keys", API_KEY, body={"name": _uid("nope"), "role": "admin"})
        self.assertIn(no_mint.exception.status, (403, 404, 405))

    # ------------------------------------------------------------------
    # Suite 02: Core Lifecycle, Idempotency, Exec/Named/Stream, Pause/Resume, Fork, Paginator
    # ------------------------------------------------------------------
    def test_02_sandbox_lifecycle_idempotency_stream_pause_fork(self):
        idem_key = _uid("idem")
        tag = _uid("meta")
        sbx = Sandbox.create(
            template="agent-4g",
            timeout=300,
            idle_timeout=300,
            max_lifetime=1800,
            auto_pause=True,
            auto_resume=True,
            env_vars={"E2E_TAG": tag},
            metadata={"suite": tag},
            idempotency_key=idem_key,
        )
        forked_id = None
        try:
            # Idempotency-Key deduplication
            sbx_dup = Sandbox.create(
                template="agent-4g",
                timeout=300,
                idempotency_key=idem_key,
            )
            self.assertEqual(sbx.sandbox_id, sbx_dup.sandbox_id)

            # connect()
            reconn = Sandbox.connect(sbx.sandbox_id)
            self.assertEqual(reconn.sandbox_id, sbx.sandbox_id)

            # exec() & env var check
            r = sbx.exec("echo $E2E_TAG && echo ok")
            self.assertEqual(r["exit_code"], 0)
            self.assertIn(tag, r["stdout"])

            # exec_named() idempotent command caching
            n1 = sbx.exec_named("date +%s%N", name="e2e-idem-cmd", ttl_seconds=120)
            n2 = sbx.exec_named("date +%s%N", name="e2e-idem-cmd", ttl_seconds=120)
            self.assertEqual(n1.get("stdout"), n2.get("stdout"))

            # exec_stream() SSE streaming
            events = list(sbx.exec_stream("echo stream_line_1 && echo stream_line_2"))
            joined = "".join(str(e.get("data", "")) + str(e.get("stdout", "")) for e in events)
            self.assertIn("stream_line_1", joined)
            self.assertIn("stream_line_2", joined)

            # list_paginated()
            pag = Sandbox.list_paginated(limit=10, metadata={"suite": tag})
            found_ids = [item.get("sandboxID") or item.get("sandbox_id") for item in pag]
            self.assertIn(sbx.sandbox_id, found_ids)

            # why_awake(), metrics(), events()
            awake = sbx.why_awake()
            self.assertEqual(awake.get("sandbox_id"), sbx.sandbox_id)
            self.assertIsInstance(sbx.metrics(hours=1), dict)
            self.assertIsInstance(sbx.events(), dict)

            # Write workspace marker, pause, and verify resume preserves state
            sbx.fs.write("/workspace/persist.txt", f"state-{tag}")
            sbx.pause()
            time.sleep(1)
            resumed = sbx.exec("cat /workspace/persist.txt")
            self.assertEqual(resumed["exit_code"], 0)
            self.assertEqual(resumed["stdout"].strip(), f"state-{tag}")

            # Fork sandbox -> verify workspace copied + rotated envd token
            fork_res = sbx.fork(workspace_path="/workspace")
            forked_id = fork_res["forked_sandbox_id"]
            self.assertTrue(fork_res.get("rotated_envd_token"))
            forked = Sandbox.connect(forked_id)
            self.assertEqual(forked.fs.read_text("/workspace/persist.txt").strip(), f"state-{tag}")
            forked.kill()
            forked_id = None

            # Destroy with metered usage
            dest = sbx.destroy()
            self.assertTrue(dest.get("deleted"))
            sbx = None
        finally:
            if forked_id:
                _safe_cleanup(lambda: Sandbox.connect(forked_id).kill())
            if sbx is not None:
                _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 03: Security, Zero-Secret Credential Broker, Scrubbing, SSRF, Deny-All, CIDRs
    # ------------------------------------------------------------------
    def test_03_security_broker_secrets_scrubbing_ssrf_and_deny_all(self):
        secret_val = f"tnl_secret_{uuid.uuid4().hex}"
        sbx = Sandbox.create(
            template="agent-4g",
            timeout=300,
            allowed_domains=["postman-echo.com"],
            denied_cidrs=["198.51.100.200/32"],
            call_budget=10,
            inspect_l7=True,
            secrets=[
                SecretRule(
                    name="echo_auth",
                    domain="postman-echo.com",
                    header="X-Tenelis-Injected",
                    value=secret_val,
                    prefix="Bearer ",
                )
            ],
        )
        try:
            # 1. Policy inspection must NEVER leak secret value
            pol = sbx.policy()
            self.assertNotIn(secret_val, json.dumps(pol))

            # 2. Zero-secret guest: secret value must NEVER exist in guest environment
            env_out = sbx.exec("env")
            self.assertNotIn(secret_val, env_out["stdout"])

            # 3. Allowlisted HTTPS request succeeds; broker injects header upstream AND scrubs reflection from response!
            ok_resp = sbx.exec("curl -sS -m 15 https://postman-echo.com/headers")
            self.assertEqual(ok_resp["exit_code"], 0, ok_resp["stderr"])
            self.assertIn("x-tenelis-injected", ok_resp["stdout"].lower())
            self.assertNotIn(secret_val, ok_resp["stdout"], "Reflected secret must be scrubbed from response!")

            # 4. Non-allowlisted domain MUST be blocked by broker/nftables
            blocked = sbx.exec("curl -sS -m 10 -o /dev/null -w '%{http_code}' https://example.com || true")
            self.assertNotEqual(blocked["stdout"].strip(), "200", f"example.com should be blocked, got: {blocked}")

            # 5. SSRF metadata IP MUST be blocked
            ssrf = sbx.exec("curl -sS -m 5 -o /dev/null -w '%{http_code}' http://169.254.169.254/latest/meta-data/ || true")
            self.assertNotEqual(ssrf["stdout"].strip(), "200", f"SSRF metadata should be blocked, got: {ssrf}")

            # 6. Instant credential revocation
            rev = sbx.revoke_secrets()
            self.assertTrue(rev.get("revoked"))
        finally:
            _safe_cleanup(sbx.kill)

        # 7. deny_all=True blocks even postman-echo.com
        sbx_deny = Sandbox.create(template="agent-4g", timeout=180, deny_all=True)
        try:
            res = sbx_deny.exec("curl -sS -m 10 -o /dev/null -w '%{http_code}' https://postman-echo.com/get || true")
            self.assertNotEqual(res["stdout"].strip(), "200", f"deny_all should block outbound, got: {res}")
        finally:
            _safe_cleanup(sbx_deny.kill)

    # ------------------------------------------------------------------
    # Suite 04: Human-in-the-Loop (HITL) Approvals (Live Approve + Deny)
    # ------------------------------------------------------------------
    def test_04_hitl_approvals_approve_and_deny(self):
        sbx = Sandbox.create(
            template="agent-4g",
            timeout=300,
            allowed_domains=["postman-echo.com"],
            approval_domains=["postman-echo.com"],
        )
        try:
            # --- Flow A: Approve ---
            approve_result = {}

            def run_approved_curl():
                approve_result["res"] = sbx.exec("curl -sS -m 30 https://postman-echo.com/get?hitl=approve")

            t1 = threading.Thread(target=run_approved_curl, daemon=True)
            t1.start()

            apr_id = None
            deadline = time.time() + 20
            while time.time() < deadline:
                pending = sbx.approvals(status="pending")
                if pending:
                    apr_id = pending[0]["id"]
                    break
                time.sleep(0.3)

            self.assertIsNotNone(apr_id, "Expected pending HITL approval for sandbox request")
            dec = Sandbox.decide_approval(apr_id, True, decided_by="e2e-suite", reason="approved live test")
            self.assertEqual(dec.get("status"), "approved")
            t1.join(timeout=30)
            self.assertFalse(t1.is_alive())
            self.assertEqual(approve_result["res"]["exit_code"], 0, approve_result)
            self.assertIn("hitl", approve_result["res"]["stdout"])

            # --- Flow B: Deny ---
            deny_result = {}

            def run_denied_curl():
                deny_result["res"] = sbx.exec("curl -sS -m 30 -w '\\nHTTP:%{http_code}' https://postman-echo.com/get?hitl=deny || true")

            t2 = threading.Thread(target=run_denied_curl, daemon=True)
            t2.start()

            apr_id2 = None
            deadline2 = time.time() + 20
            while time.time() < deadline2:
                pending = [a for a in sbx.approvals(status="pending") if a.get("id") != apr_id]
                if pending:
                    apr_id2 = pending[0]["id"]
                    break
                time.sleep(0.3)

            self.assertIsNotNone(apr_id2, "Expected second pending HITL approval for deny test")
            dec2 = Sandbox.decide_approval(apr_id2, False, decided_by="e2e-suite", reason="denied live test")
            self.assertEqual(dec2.get("status"), "denied")
            t2.join(timeout=30)
            self.assertFalse(t2.is_alive())
            self.assertNotIn("HTTP:200", deny_result["res"]["stdout"], f"Denied HITL request should not succeed: {deny_result}")
        finally:
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 05: Forensic Audit, Spend Meter & Per-Sandbox Budgets
    # ------------------------------------------------------------------
    def test_05_audit_and_billing_budgets(self):
        sbx = Sandbox.create(template="agent-4g", timeout=180)
        try:
            sbx.exec("echo audit_event_check")
            aud_json = sbx.audit_log(format="json")
            self.assertIsInstance(aud_json, dict)
            aud_ndjson = sbx.audit_log(format="ndjson")
            self.assertIsInstance(aud_ndjson, str)

            ver = sbx.audit_verify()
            self.assertTrue(ver.get("valid"), f"Forensic audit chain failed verification: {ver}")

            q = sbx.audit_query(limit=20)
            self.assertIsInstance(q, dict)
            exp = sbx.audit_export(limit=20)
            self.assertIsInstance(exp, dict)

            spend = sbx.spend()
            self.assertIn("spent_usd", spend)

            # Per-sandbox budget
            sbx.set_sandbox_budget(25.0)
            b = sbx.get_sandbox_budget()
            self.assertIsInstance(b, dict)
            top = sbx.top_up_sandbox_budget(5.0)
            self.assertIsInstance(top, dict)
        finally:
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 06: Live File System (fs) & Pre-Signed Direct Upload/Download URLs
    # ------------------------------------------------------------------
    def test_06_filesystem_and_presigned_urls(self):
        sbx = Sandbox.create(template="agent-4g", timeout=180)
        try:
            sbx.fs.mkdir("/workspace/fs_e2e")
            sbx.fs.write("/workspace/fs_e2e/hello.txt", "alpha beta gamma\n")
            self.assertEqual(sbx.fs.read_text("/workspace/fs_e2e/hello.txt"), "alpha beta gamma\n")
            self.assertEqual(sbx.fs.read("/workspace/fs_e2e/hello.txt"), b"alpha beta gamma\n")

            entries = sbx.fs.list("/workspace/fs_e2e")
            names = [e.name for e in entries]
            self.assertTrue(any("hello.txt" in str(n) for n in names))

            hits = sbx.fs.search("beta", path="/workspace/fs_e2e", glob="*.txt")
            self.assertTrue(hits and hits[0].line == 1)

            sbx.fs.replace("beta", "BETA_2", path="/workspace/fs_e2e", glob="*.txt")
            self.assertIn("BETA_2", sbx.fs.read_text("/workspace/fs_e2e/hello.txt"))

            sbx.fs.move("/workspace/fs_e2e/hello.txt", "/workspace/fs_e2e/moved.txt")
            self.assertIn("BETA_2", sbx.fs.read_text("/workspace/fs_e2e/moved.txt"))

            # Pre-signed GET (no API key!)
            dl = sbx.fs.presign("/workspace/fs_e2e/moved.txt", method="GET", expires_in_seconds=120)
            get_req = urllib.request.Request(dl["url"], headers={"User-Agent": "tenelis-e2e/1.0"})
            with urllib.request.urlopen(get_req, timeout=15) as r:
                self.assertIn("BETA_2", r.read().decode())

            # Pre-signed PUT (no API key!)
            ul = sbx.fs.presign("/workspace/fs_e2e/direct_put.txt", method="PUT", expires_in_seconds=120)
            put_req = urllib.request.Request(
                ul["url"],
                data=b"uploaded-via-presigned",
                method="PUT",
                headers={"User-Agent": "tenelis-e2e/1.0"},
            )
            with urllib.request.urlopen(put_req, timeout=15) as r:
                self.assertLess(r.status, 300)
            self.assertEqual(sbx.fs.read_text("/workspace/fs_e2e/direct_put.txt"), "uploaded-via-presigned")

            sbx.fs.remove("/workspace/fs_e2e", recursive=True)
        finally:
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 07: Git Operations (clone, status, add, commit, branches, checkout, push, pull)
    # ------------------------------------------------------------------
    def test_07_git_operations(self):
        sbx = Sandbox.create(
            template="agent-4g",
            timeout=180,
            allowed_domains=["github.com"],
        )
        try:
            # Security check: local filesystem path clone must be rejected
            with self.assertRaises(TenelisError) as sec_err:
                sbx.git.clone("/tmp/origin.git", path="/workspace/bad_repo")
            self.assertEqual(sec_err.exception.status, 400)

            # Real HTTPS git clone, status, add, commit, branches, checkout, pull
            sbx.git.clone("https://github.com/octocat/Hello-World.git", path="/workspace/repo", depth=1)
            sbx.fs.write("/workspace/repo/e2e_file.txt", "git-e2e-data\n")
            st = sbx.git.status("/workspace/repo")
            self.assertIsInstance(st, dict)

            sbx.git.add(["e2e_file.txt"], path="/workspace/repo")
            sbx.git.commit("add e2e_file.txt", path="/workspace/repo", author_name="E2E", author_email="e2e@tenelis.com")
            sbx.git.pull(path="/workspace/repo", remote="origin", branch="master")

            sbx.git.checkout("feat-e2e", path="/workspace/repo", create=True)
            br = sbx.git.branches("/workspace/repo")
            self.assertIn("feat-e2e", json.dumps(br))
        finally:
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 08: Stateful Code Interpreter & Persistent Process Sessions
    # ------------------------------------------------------------------
    def test_08_code_interpreter_and_sessions(self):
        sbx = Sandbox.create(template="agent-4g", timeout=180)
        try:
            # Stateful Code Interpreter
            ctx = sbx.code_interpreter.create_context(context_id="e2e_ctx", cwd="/workspace")
            self.assertIsInstance(ctx, dict)
            ctxs = sbx.code_interpreter.list_contexts()
            self.assertTrue(any(c.get("id") == "e2e_ctx" or c.get("context_id") == "e2e_ctx" for c in ctxs))

            sbx.code_interpreter.run_code("val = 21\nimport math", context_id="e2e_ctx")
            r2 = sbx.code_interpreter.run_code("val * 2 + int(math.sqrt(16))", context_id="e2e_ctx")
            self.assertIn("46", json.dumps(r2))
            sbx.code_interpreter.delete_context("e2e_ctx")

            # Persistent Process Sessions
            sbx.sessions.create("sess_e2e")
            slist = sbx.sessions.list()
            self.assertTrue(any(s.get("id") == "sess_e2e" or s.get("session_id") == "sess_e2e" for s in slist))

            cmd = sbx.sessions.exec("sess_e2e", "echo tick_1; sleep 0.2; echo tick_2", async_mode=True)
            cmd_id = cmd.get("cmd_id") or cmd.get("command_id") or cmd.get("id")
            self.assertTrue(cmd_id)
            time.sleep(0.8)
            logs = sbx.sessions.logs("sess_e2e", cmd_id, offset=0)
            self.assertIn("tick_1", json.dumps(logs))
            self.assertIn("tick_2", json.dumps(logs))
            sbx.sessions.delete("sess_e2e")
        finally:
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 09: Persistent Volumes, Offline I/O, RW/RO Mounts, Export/Import & B2 Backup/Restore
    # ------------------------------------------------------------------
    def test_09_volumes_mounts_and_b2_backup_restore(self):
        vol = Sandbox.create_volume(_uid("e2e-vol"), size_mb=512)
        vol_id = vol["id"]
        sbx_rw = None
        sbx_ro = None
        try:
            vols = Sandbox.list_volumes()
            self.assertTrue(any(v["id"] == vol_id for v in vols))

            Sandbox.upload_volume_file(vol_id, "seed.txt", b"seed-from-host")
            self.assertEqual(Sandbox.download_volume_file(vol_id, "seed.txt"), b"seed-from-host")
            meta = Sandbox.get_volume(vol_id)
            self.assertEqual(meta["volume"]["id"], vol_id)

            # Export / import round-trip
            tar_bytes = Sandbox.export_volume(vol_id)
            with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:gz") as tf:
                self.assertTrue(any("seed.txt" in m.name for m in tf.getmembers()))
            Sandbox.import_volume(vol_id, tar_bytes, replace=False)

            # Encrypted Backblaze B2 backup & restore
            bk = Sandbox.backup_volume(vol_id)
            self.assertIsInstance(bk, dict)
            bks = Sandbox.list_volume_backups(vol_id)
            self.assertGreaterEqual(len(bks.get("backups", [])), 1)
            Sandbox.delete_volume_file(vol_id, "seed.txt")
            Sandbox.restore_volume(vol_id, replace=True)
            self.assertEqual(Sandbox.download_volume_file(vol_id, "seed.txt"), b"seed-from-host")

            # RW VolumeMount + sync_volumes() + export_dir()
            sbx_rw = Sandbox.create(
                template="agent-4g",
                timeout=180,
                volumes=[VolumeMount(volume_id=vol_id, mount_path="/workspace/vol", read_only=False)],
            )
            self.assertEqual(sbx_rw.fs.read_text("/workspace/vol/seed.txt"), "seed-from-host")
            sbx_rw.fs.write("/workspace/vol/from_vm.txt", "written-in-vm")
            sbx_rw.sync_volumes()
            exp_bytes = sbx_rw.export_dir("/workspace/vol")
            self.assertGreater(len(exp_bytes), 20)
            sbx_rw.kill()
            sbx_rw = None
            self.assertEqual(Sandbox.download_volume_file(vol_id, "from_vm.txt"), b"written-in-vm")

            # RO VolumeMount prevents writes
            sbx_ro = Sandbox.create(
                template="agent-4g",
                timeout=180,
                volumes=[VolumeMount(volume_id=vol_id, mount_path="/workspace/ro_vol", read_only=True)],
            )
            self.assertEqual(sbx_ro.fs.read_text("/workspace/ro_vol/from_vm.txt"), "written-in-vm")
            ro_attempt = sbx_ro.exec("touch /workspace/ro_vol/forbidden.txt 2>&1; echo EXIT:$?")
            self.assertNotIn("EXIT:0", ro_attempt["stdout"], f"RO mount should block writes: {ro_attempt}")
            sbx_ro.kill()
            sbx_ro = None
        finally:
            if sbx_rw is not None:
                _safe_cleanup(sbx_rw.kill)
            if sbx_ro is not None:
                _safe_cleanup(sbx_ro.kill)
            _safe_cleanup(Sandbox.delete_volume, vol_id)

    # ------------------------------------------------------------------
    # Suite 10: 1-to-Many Memory+Disk Snapshots & Exit Snapshots
    # ------------------------------------------------------------------
    def test_10_memory_snapshots_and_exit_snapshots(self):
        sbx = Sandbox.create(template="agent-4g", timeout=180)
        snap_id = None
        clone = None
        exit_snap_id = None
        try:
            sbx.fs.write("/workspace/snap_marker.txt", "snap-state-42")
            snap = sbx.create_snapshot(_uid("snap"))
            snap_id = snap.get("snapshot_id") or snap.get("snapshotID") or snap.get("id")
            self.assertTrue(snap_id)

            snaps = Sandbox.list_snapshots()
            self.assertTrue(any((s.get("snapshot_id") or s.get("id")) == snap_id for s in snaps))

            clone = Sandbox.spawn_from_snapshot(snap_id, timeout=180)
            self.assertEqual(clone.fs.read_text("/workspace/snap_marker.txt"), "snap-state-42")
            clone.kill()
            clone = None
        finally:
            if clone is not None:
                _safe_cleanup(clone.kill)
            _safe_cleanup(sbx.kill)
            if snap_id:
                _safe_cleanup(Sandbox.delete_snapshot, snap_id)

        # Exit snapshot auto-capture on destroy
        sbx_exit = Sandbox.create(template="agent-4g", timeout=180, exit_snapshot=True)
        exit_rec_id = None
        try:
            sbx_exit.fs.write("/workspace/exit_note.txt", "captured-on-exit")
            dest = sbx_exit.destroy()
            exit_snap_id = dest.get("exit_snapshot_id")
            exits = Sandbox.list_exit_snapshots()
            self.assertIsInstance(exits, list)
            if exit_snap_id:
                matched = [e for e in exits if exit_snap_id in (e.get("id"), e.get("snapshot_id"))]
                self.assertTrue(matched, f"{exit_snap_id} not found in {exits[:3]}")
                exit_rec_id = matched[0].get("id")
        finally:
            if exit_rec_id:
                _safe_cleanup(Sandbox.delete_exit_snapshot, exit_rec_id)

    # ------------------------------------------------------------------
    # Suite 11: Checkpoints, Rollback, Live Branching, Timeline & Scale-to-Zero
    # ------------------------------------------------------------------
    def test_11_checkpoints_branching_timeline_and_scale_to_zero(self):
        sbx = Sandbox.create(template="agent-4g", timeout=240)
        branch_ids = []
        try:
            sbx.fs.write("/workspace/version.txt", "v1")
            cp = sbx.checkpoint("v1-clean", description="baseline")
            cp_id = cp.get("id") or cp.get("checkpoint_id") or cp.get("checkpoint", {}).get("id")
            self.assertTrue(cp_id, cp)

            cps = sbx.checkpoints()
            self.assertIn(cp_id, json.dumps(cps))

            sbx.fs.write("/workspace/version.txt", "v2-dirty")
            sbx.rollback(cp_id, clean=True)
            self.assertEqual(sbx.fs.read_text("/workspace/version.txt"), "v1")

            br = sbx.branch(count=2, branch_names=["br-a", "br-b"], checkpoint_id=cp_id)
            for item in br.get("branches") or br.get("sandboxes") or []:
                bid = item.get("sandbox_id") or item.get("sandboxID")
                if bid:
                    branch_ids.append(bid)
            self.assertGreaterEqual(len(branch_ids), 2, br)

            tl = sbx.timeline()
            self.assertIsInstance(tl, dict)

            # Scale-to-zero & standby
            s2z = sbx.set_scale_to_zero(enabled=True, cooldown_seconds=300, wake_timeout_seconds=20)
            self.assertIsInstance(s2z, dict)
            got = sbx.get_scale_to_zero()
            self.assertTrue(got.get("enabled", True))
            st = sbx.standby()
            self.assertIsInstance(st, dict)
            woke = sbx.exec("cat /workspace/version.txt")
            self.assertEqual(woke["stdout"].strip(), "v1")
        finally:
            for bid in branch_ids:
                _safe_cleanup(lambda b=bid: Sandbox.connect(b).kill())
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 12: Live Management (patch, resize, backup/restore, update_template) & Private Tenant Mesh
    # ------------------------------------------------------------------
    def test_12_live_management_backups_and_tenant_mesh(self):
        sbx = Sandbox.create(template="agent-4g", timeout=240)
        try:
            sbx.patch(name=_uid("patched"), metadata={"tier": "gold"}, env={"LIVE_PATCH": "1"}, idle_timeout=600)
            rz = sbx.resize(cpu=2, memory_mb=4096)
            self.assertIsInstance(rz, dict)

            sbx.fs.write("/workspace/backup_me.txt", "backup-v1")
            bk = sbx.create_backup(slot="on_demand")
            bk_id = bk.get("id") or bk.get("backup_id") or bk.get("backup", {}).get("id")
            self.assertTrue(bk_id, bk)
            bks = sbx.list_backups()
            self.assertIn(bk_id, json.dumps(bks))

            sbx.fs.write("/workspace/backup_me.txt", "corrupted")
            sbx.restore_backup(bk_id)
            self.assertEqual(sbx.fs.read_text("/workspace/backup_me.txt"), "backup-v1")

            upd = sbx.update_template("agent-4g")
            self.assertIsInstance(upd, dict)

            # Private Tenant Mesh
            mesh_name = _uid("node")
            sbx.set_mesh(name=mesh_name, exposed_ports=[8080], enabled=True)
            m = sbx.mesh()
            self.assertIn(mesh_name, json.dumps(m))
            sbx.sync_mesh_hosts()
            peers = Sandbox.mesh_peers()
            self.assertIsInstance(peers, dict)
            dns = Sandbox.mesh_dns(f"{mesh_name}.internal")
            self.assertIsInstance(dns, dict)
        finally:
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 13: SSH, Signed Private Previews, Custom Domains, Public Ports, Tunnels & Proxies
    # ------------------------------------------------------------------
    def test_13_ssh_previews_domains_ports_tunnels_and_proxies(self):
        sbx = Sandbox.create(template="agent-4g", timeout=240)
        domain_id = None
        proxy_id = None
        try:
            # SSH tokens
            ssh = sbx.create_ssh_access(expires_in_minutes=30)
            tok_id = ssh.get("id") or ssh.get("token_id")
            self.assertTrue(tok_id, ssh)
            toks = sbx.list_ssh_tokens()
            self.assertTrue(any((t.get("id") or t.get("token_id")) == tok_id for t in toks))
            sbx.revoke_ssh_access(tok_id)

            # Start real HTTP server inside sandbox on port 8080 for preview + tunnel checks
            sbx.fs.write("/workspace/index.html", "TENELIS_PREVIEW_OK")
            sbx.sessions.create("http_srv")
            sbx.sessions.exec("http_srv", "python3 -m http.server 8080 --directory /workspace", async_mode=True)
            time.sleep(1.0)

            # Private Preview enforcement + signed URL access
            sbx.set_preview_policy(private=True)
            pv = sbx.create_preview_token(port=8080, expires_in_minutes=15, enforce_private=True)
            signed_url = pv.get("url") or pv.get("signed_url")
            self.assertTrue(signed_url, pv)
            signed_req = urllib.request.Request(signed_url, headers={"User-Agent": "tenelis-e2e/1.0"})
            with urllib.request.urlopen(signed_req, timeout=15) as r:
                self.assertIn("TENELIS_PREVIEW_OK", r.read().decode())

            # Unauthenticated preview URL should be rejected when private=True
            bare_url = signed_url.split("?")[0]
            try:
                bare_req = urllib.request.Request(bare_url, headers={"User-Agent": "tenelis-e2e/1.0"})
                urllib.request.urlopen(bare_req, timeout=15)
                self.fail("Unauthenticated private preview URL should have been rejected!")
            except urllib.error.HTTPError as e:
                self.assertIn(e.code, (401, 403))

            # Raw TCP Tunnel creation + list + direct tunnel URL
            tun = sbx.create_tunnel(port=8080, protocol="tcp", expires_in_minutes=15)
            self.assertTrue(tun.get("token"), tun)
            self.assertTrue(tun.get("websocket_url"), tun)
            tuns = sbx.list_tunnels()
            self.assertIsInstance(tuns, dict)
            self.assertIn("/tunnels/8080", sbx.direct_tunnel_url(8080))

            # Public Ports CRUD
            pp = sbx.expose_public_port(8080, slug=_uid("pp"))
            pp_id = pp.get("id") or pp.get("port_id") or pp.get("public_port", {}).get("id")
            self.assertTrue(pp_id, pp)
            pps = sbx.list_public_ports()
            self.assertIn(pp_id, json.dumps(pps))
            sbx.delete_public_port(pp_id)

            # Custom Domains CRUD
            dom_name = f"{_uid('e2e')}.example.com"
            dom = Sandbox.create_domain(dom_name)
            domain_id = dom.get("id") or dom.get("domain", {}).get("id")
            self.assertTrue(domain_id, dom)
            doms = Sandbox.list_domains()
            self.assertIn(domain_id, json.dumps(doms))
            got_dom = Sandbox.get_domain(domain_id)
            self.assertIn(domain_id, json.dumps(got_dom))
            Sandbox.verify_domain(domain_id)
            Sandbox.delete_domain(domain_id)
            domain_id = None

            # Egress Proxies CRUD
            px = Sandbox.create_proxy(_uid("px"), allowed_cidrs=["1.1.1.1/32"])
            proxy_id = px.get("id") or px.get("proxy", {}).get("id")
            self.assertTrue(proxy_id, px)
            pxs = Sandbox.list_proxies()
            self.assertTrue(any(p.get("id") == proxy_id for p in pxs))
            Sandbox.delete_proxy(proxy_id)
            proxy_id = None
        finally:
            if domain_id:
                _safe_cleanup(Sandbox.delete_domain, domain_id)
            if proxy_id:
                _safe_cleanup(Sandbox.delete_proxy, proxy_id)
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 14: Lifecycle, Cold Archive & Restore, and Webhooks (Create/List/Test/Deliveries/Delete)
    # ------------------------------------------------------------------
    def test_14_archives_and_webhooks(self):
        sbx = Sandbox.create(template="agent-4g", timeout=180)
        archive_id = None
        restored_id = None
        webhook_id = None
        try:
            sbx.fs.write("/workspace/archive_note.txt", "cold-b2-archive")
            sbx.set_lifecycle(auto_archive_minutes=60, auto_delete_minutes=120)
            arch = sbx.archive(workspace_path="/workspace")
            archive_id = arch.get("id") or arch.get("archive_id") or arch.get("archive", {}).get("id")
            self.assertTrue(archive_id, arch)

            archs = Sandbox.list_archives()
            self.assertTrue(any((a.get("id") or a.get("archive_id")) == archive_id for a in archs))

            rest = Sandbox.restore_archive(archive_id)
            restored_id = rest.get("sandbox_id") or rest.get("sandboxID")
            self.assertTrue(restored_id, rest)
            rest_sbx = Sandbox.connect(restored_id)
            self.assertEqual(rest_sbx.fs.read_text("/workspace/archive_note.txt"), "cold-b2-archive")
            rest_sbx.kill()
            restored_id = None

            Sandbox.delete_archive(archive_id)
            archive_id = None

            # Webhooks
            wh = Sandbox.create_webhook(
                "https://postman-echo.com/post",
                events=["sandbox.created", "webhook.test"],
                description="e2e-webhook",
            )
            webhook_id = wh.get("id") or wh.get("webhook", {}).get("id")
            self.assertTrue(webhook_id, wh)
            whs = Sandbox.list_webhooks()
            self.assertTrue(any(w.get("id") == webhook_id for w in whs))
            Sandbox.test_webhook(webhook_id)
            delivs = Sandbox.webhook_deliveries(webhook_id)
            self.assertIsInstance(delivs, dict)
            Sandbox.delete_webhook(webhook_id)
            webhook_id = None
        finally:
            if restored_id:
                _safe_cleanup(lambda: Sandbox.connect(restored_id).kill())
            if archive_id:
                _safe_cleanup(Sandbox.delete_archive, archive_id)
            if webhook_id:
                _safe_cleanup(Sandbox.delete_webhook, webhook_id)
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 15: Declarative Image Builder, Cloud Bucket Mounts & In-Sandbox MCP Gateway
    # ------------------------------------------------------------------
    def test_15_declarative_image_buckets_and_sandbox_mcp(self):
        img = Image.base("agent-4g", name=_uid("img")).env("E2E_BUILT", "yes").run("echo built_ok")
        built = Sandbox.build_image(img)
        self.assertIsInstance(built, dict)

        sbx = Sandbox.create(template="agent-4g", timeout=180)
        try:
            # Zero-secret default cloud bucket mount (host-mediated B2/S3)
            mnt = sbx.mount_bucket(
                CloudBucketMount(use_default_bucket=True, mount_path="/mnt/e2e_bucket", prefix=f"{_uid('bkt')}/")
            )
            self.assertIsInstance(mnt, dict)
            mounts = sbx.list_buckets()
            self.assertGreaterEqual(len(mounts), 1)
            sbx.fs.write("/mnt/e2e_bucket/hello.txt", "bucket-sync-test")
            synced = sbx.sync_buckets()
            self.assertIsInstance(synced, dict)

            # Per-sandbox MCP gateway
            mcp_cfg = sbx.configure_mcp(servers=[], include_builtins=True)
            self.assertIsInstance(mcp_cfg, dict)
            got_mcp = sbx.get_mcp()
            self.assertIsInstance(got_mcp, dict)
        finally:
            _safe_cleanup(sbx.kill)

    # ------------------------------------------------------------------
    # Suite 16: Serverless Compute (Queue, Dict, TenelisApp, Functions, Batch, Cron, Workflow, TaskQueue)
    # ------------------------------------------------------------------
    def test_16_serverless_compute_queues_dicts_workflows_and_task_queues(self):
        # 1. Distributed Queue
        qname = _uid("q")
        q = Queue.from_name(qname)
        try:
            q.put({"k": 1})
            q.put_many([{"k": 2}, {"k": 3}])
            self.assertEqual(q.len(), 3)
            self.assertEqual(q.get(), {"k": 1})
            rest = q.get_many(max_items=5)
            self.assertEqual(rest, [{"k": 2}, {"k": 3}])
        finally:
            _safe_cleanup(q.delete)

        # 2. Distributed Dict
        dname = _uid("d")
        d = Dict.from_name(dname)
        try:
            d.put("alpha", 123, ttl_seconds=120)
            d["beta"] = {"nested": True}
            self.assertEqual(d.get("alpha"), 123)
            self.assertEqual(d["beta"], {"nested": True})
            self.assertIn("alpha", d.keys())
            self.assertIn("beta", d.items())
            del d["alpha"]
            self.assertIsNone(d.get("alpha"))
        finally:
            _safe_cleanup(d.delete)

        # 3. TenelisApp: Function + Batch (.map / .starmap) + Cron + Web Endpoint + Workflow + TaskQueue
        app = TenelisApp(_uid("e2eapp"))

        @app.function(slug=_uid("fn-dbl"), schedule=Cron("0 6 * * *", timezone="UTC"))
        def double(x):
            return x * 2

        @app.function(slug=_uid("fn-add"))
        def add_pair(a, b):
            return a + b

        @app.fastapi_endpoint(slug=_uid("fn-web"), public=True)
        def hello_web(request):
            return {"ok": True, "source": "tenelis-e2e"}

        @app.workflow(slug=_uid("wf-e2e"))
        def simple_wf(x):
            return {"doubled": x * 2}

        @app.task_queue(
            slug=_uid("tq-e2e"),
            autoscaler=QueueDepthAutoscaler(min_containers=0, max_containers=2, tasks_per_container=1, keep_warm_seconds=60),
        )
        def square_task(payload):
            n = payload.get("n", 0) if isinstance(payload, dict) else payload
            return {"sq": n * n}

        try:
            app.deploy()
            # Function remote() + map() + starmap()
            self.assertEqual(double.remote(21), 42)
            self.assertEqual(double.map([1, 2, 3], concurrency=2), [2, 4, 6])
            self.assertEqual(add_pair.starmap([(2, 3), (10, 5)], concurrency=2), [5, 15])

            # Durable Workflow run() + get_run()
            wf_run = simple_wf.run(11, idempotency_key=_uid("wfidem"), wait_timeout_sec=90)
            run_id = wf_run.get("id") or wf_run.get("run_id")
            self.assertTrue(run_id, wf_run)
            got_run = simple_wf.get_run(run_id)
            self.assertEqual(got_run.get("status"), "completed", got_run)

            # TaskQueue put() + wait() + list_tasks() + update_autoscaler()
            enq = square_task.put({"n": 9})
            task_id = enq.get("id") or enq.get("task_id") or enq.get("task", {}).get("id")
            self.assertTrue(task_id, enq)
            done_task = square_task.wait(task_id, timeout=90)
            self.assertEqual(done_task.get("status"), "completed", done_task)
            self.assertIsInstance(square_task.list_tasks(), dict)
            square_task.update_autoscaler(QueueDepthAutoscaler(min_containers=0, max_containers=3))
        finally:
            if double.cron_id:
                _safe_cleanup(_http_json, "DELETE", f"{API_URL}/v1/crons/{double.cron_id}", API_KEY)
            for fn_obj in (double, add_pair, hello_web):
                if fn_obj.function_id:
                    _safe_cleanup(_http_json, "DELETE", f"{API_URL}/v1/functions/{fn_obj.function_id}", API_KEY)
            if simple_wf.workflow_id:
                _safe_cleanup(_http_json, "DELETE", f"{API_URL}/v1/workflows/{simple_wf.workflow_id}", API_KEY)
            if square_task.queue_id:
                _safe_cleanup(_http_json, "DELETE", f"{API_URL}/v1/task-queues/{square_task.queue_id}", API_KEY)

    # ------------------------------------------------------------------
    # Suite 17: Specialized Templates (Desktop + CDP, Docker-in-Docker, Android 14, Agent Harness)
    # ------------------------------------------------------------------
    def test_17_desktop_dind_android_and_agent_harness(self):
        # 1. Desktop Computer-Use + CDP (agent-desktop-4g)
        sbx_desk = Sandbox.create(template="agent-desktop-4g", timeout=240)
        try:
            png = sbx_desk.desktop.screenshot(format="png")
            self.assertTrue(png.startswith(b"\x89PNG"), "Desktop PNG screenshot header missing")
            b64 = sbx_desk.desktop.screenshot(format="base64")
            self.assertIn("image_base64", b64)
            sbx_desk.desktop.move(200, 200)
            sbx_desk.desktop.click(200, 200)
            sbx_desk.desktop.drag(200, 200, 260, 260)
            sbx_desk.desktop.scroll("down", clicks=2, x=200, y=200)
            sbx_desk.desktop.type("hello")
            sbx_desk.desktop.key("Return")
            sbx_desk.desktop.launch(command="true")
            stream = sbx_desk.desktop.stream_url(expires_in_minutes=15)
            self.assertTrue(stream.startswith("https://"), stream)
            cdp = sbx_desk.desktop.cdp(url="about:blank", expires_in_minutes=15)
            self.assertIn("cdp_ws_url", cdp)
        finally:
            _safe_cleanup(sbx_desk.kill)

        # 2. Docker-in-Docker (agent-dind-4g)
        sbx_dind = Sandbox.create(template="agent-dind-4g", timeout=180)
        try:
            d = sbx_dind.exec("docker --version")
            self.assertEqual(d["exit_code"], 0, d["stderr"])
            self.assertIn("Docker version", d["stdout"])
        finally:
            _safe_cleanup(sbx_dind.kill)

        # 3. Android 14 (agent-android)
        sbx_and = Sandbox.create(template="agent-android", timeout=240)
        try:
            st = sbx_and.android_status()
            self.assertIsInstance(st, dict)
            if st.get("status") == "disabled":
                # Host security gate GW-C1 has privileged Android Docker disabled by default;
                # verify android_wait fails fast with structured TenelisError instead of hanging.
                with self.assertRaises(TenelisError) as and_err:
                    sbx_and.android_wait(timeout_seconds=10)
                self.assertEqual(and_err.exception.reason, "android_disabled")
            else:
                sbx_and.android_wait(timeout_seconds=120)
                sc = sbx_and.android_screenshot("webp")
                self.assertIsInstance(sc, dict)
                sbx_and.android_tap(100, 100)
                sbx_and.android_type("hi")
                sbx_and.android_key("KEYCODE_HOME")
                adb = sbx_and.android_adb("getprop ro.build.version.release")
                self.assertIsInstance(adb, dict)
        finally:
            _safe_cleanup(sbx_and.kill)

        # 4. Hosted Agent Harness & Managed Integrations
        sbx_ag = Sandbox.create(template="agent-4g", timeout=180, managed_services=True)
        try:
            resp = sbx_ag.agent_respond("Reply with OK")
            sess_id = resp.get("session_id")
            self.assertIsInstance(resp, dict)
            sessions = sbx_ag.agent_sessions()
            self.assertIsInstance(sessions, dict)
            if sess_id:
                sbx_ag.steer_session(sess_id, "stay concise", author="e2e", mode="steer")
                parts = sbx_ag.session_participants(sess_id)
                self.assertIsInstance(parts, dict)
            conn = sbx_ag.connect_integration("github")
            self.assertIsInstance(conn, dict)
            ints = sbx_ag.list_integrations()
            self.assertIsInstance(ints, dict)
        finally:
            _safe_cleanup(sbx_ag.kill)

    # ------------------------------------------------------------------
    # Suite 18: Managed Search (Brave + Exa) & Exa Research Template
    # ------------------------------------------------------------------
    def test_18_managed_search_brave_and_exa(self):
        # Verify exa-research template is listed in catalog
        tmpls = Sandbox.list_templates()
        tmpl_ids = [t.get("id") or t.get("name") for t in tmpls]
        self.assertIn("exa-research", tmpl_ids)

        # Verify Exa provider CRUD + /v1/search/exa + /v1/mcp/tools lists tenelis_exa_search
        mcp_tools = Sandbox.tools_mcp("tools/list")
        self.assertIn("tenelis_web_search", json.dumps(mcp_tools))
        self.assertIn("tenelis_exa_search", json.dumps(mcp_tools))

        # Provider keys are managed in the console; search works with whatever is configured there.
        try:
            g = Sandbox.brave_search("Firecracker microVM", count=2, method="GET")
            self.assertIsInstance(g, dict)
        except TenelisError as err:
            self.assertIn(err.status, (401, 403, 422, 503))
        try:
            ex = Sandbox.exa_search("Firecracker microVM", num_results=2, method="POST")
            self.assertIsInstance(ex, dict)
        except TenelisError as err:
            self.assertIn(err.status, (401, 403, 422, 503))

    # ------------------------------------------------------------------
    # Suite 19: AI Framework Adapters (TenelisDeepAgentSandbox, LangChain, LangGraph)
    # ------------------------------------------------------------------
    def test_19_ai_framework_adapters(self):
        with TenelisDeepAgentSandbox(template="agent-4g", timeout=180) as backend:
            self.assertTrue(backend.id)
            out = backend.execute("echo deep_agent_ok")
            self.assertEqual(out["exit_code"], 0)
            self.assertIn("deep_agent_ok", out["output"])

            backend.write_file("/workspace/agent.txt", "hello world")
            self.assertEqual(backend.read_file("/workspace/agent.txt"), "hello world")
            backend.edit_file("/workspace/agent.txt", "world", "tenelis")
            self.assertEqual(backend.read_file("/workspace/agent.txt"), "hello tenelis")
            self.assertTrue(any("agent.txt" in str(f) for f in backend.list_files("/workspace")))
            self.assertIn("tenelis", json.dumps(backend.grep("tenelis", "/workspace")))

            cp = backend.checkpoint("da-v1")
            cp_id = cp.get("id") or cp.get("checkpoint_id") or cp.get("checkpoint", {}).get("id")
            backend.write_file("/workspace/agent.txt", "changed")
            backend.rollback(cp_id)
            self.assertEqual(backend.read_file("/workspace/agent.txt"), "hello tenelis")

            tools = backend.as_langgraph_tools()
            by_name = {t.name: t for t in tools}
            self.assertIn("code_interpreter", by_name)
            self.assertIn("shell", by_name)
            ci_tool = by_name["code_interpreter"]
            rf_tool = by_name["read_file"]
            if hasattr(ci_tool, "invoke"):
                self.assertIn("42", str(ci_tool.invoke({"code": "21 * 2"})))
                self.assertIn("hello tenelis", str(rf_tool.invoke({"path": "/workspace/agent.txt"})))
            else:
                self.assertEqual(ci_tool.to_openai_schema()["type"], "function")
                self.assertIn("42", ci_tool(code="21 * 2"))
                self.assertIn("hello tenelis", rf_tool(path="/workspace/agent.txt"))

            lc_tools, lc_close = tenelis_langchain_tools(sandbox=backend.sandbox)
            lg_tools, lg_close = tenelis_langgraph_tools(sandbox=backend.sandbox)
            self.assertGreaterEqual(len(lc_tools), 4)
            self.assertGreaterEqual(len(lg_tools), 4)
            lc_close()
            lg_close()

    # ------------------------------------------------------------------
    # Suite 20: Python CLI (status, spend, audit, volume, create, exec, policy, awake, ssh, kill)
    # ------------------------------------------------------------------
    def test_20_python_cli(self):
        def run_cli(*args: str) -> str:
            proc = subprocess.run(
                [sys.executable, "-m", "tenelis.cli", "--api-url", API_URL, "--api-key", API_KEY, *args],
                capture_output=True,
                text=True,
                timeout=60,
            )
            self.assertEqual(proc.returncode, 0, f"CLI {args} failed: stdout={proc.stdout} stderr={proc.stderr}")
            return proc.stdout

        self.assertIn("{", run_cli("status"))
        self.assertIn("spent_usd", run_cli("spend"))
        self.assertIn("valid", run_cli("audit", "--verify"))
        self.assertIn("{", run_cli("audit", "--query", "--limit", "5"))

        vol_out = json.loads(run_cli("volume", "create", "--name", _uid("clivol"), "--size-mb", "128"))
        vol_id = vol_out["id"]
        sbx_id = None
        try:
            self.assertIn(vol_id, run_cli("volume", "list"))
            self.assertIn(vol_id, run_cli("volume", "get", vol_id))
            with tempfile.NamedTemporaryFile(delete=False) as tmp:
                tmp.write(b"cli-vol-payload")
                tmp_path = tmp.name
            try:
                run_cli("volume", "upload", vol_id, tmp_path, "cli.txt")
                self.assertEqual(run_cli("volume", "download", vol_id, "cli.txt"), "cli-vol-payload")
            finally:
                os.unlink(tmp_path)

            created = json.loads(
                run_cli("create", "--template", "agent-4g", "--timeout", "180", "--allow-domain", "postman-echo.com")
            )
            sbx_id = created["sandbox_id"]
            self.assertIn("cli_ok", run_cli("exec", sbx_id, "echo cli_ok"))
            self.assertIn("{", run_cli("policy", sbx_id))
            self.assertIn(sbx_id, run_cli("awake", sbx_id))
            self.assertIn("{", run_cli("ssh", sbx_id))
            run_cli("kill", sbx_id)
            sbx_id = None
        finally:
            if sbx_id:
                _safe_cleanup(run_cli, "kill", sbx_id)
            _safe_cleanup(run_cli, "volume", "delete", vol_id)

    # ------------------------------------------------------------------
    # Helper: minimal RFC 6455 TLS WebSocket client (zero external deps)
    # ------------------------------------------------------------------
    @staticmethod
    def _ws_exchange(ws_url: str, api_key: str, send_texts: list[str], read_timeout: float = 6.0) -> list[str]:
        u = urllib.parse.urlparse(ws_url)
        host = u.hostname or "api.tenelis.com"
        port = u.port or (443 if u.scheme == "wss" else 80)
        path = (u.path or "/") + (f"?{u.query}" if u.query else "")
        raw_sock = socket.create_connection((host, port), timeout=15)
        if u.scheme == "wss":
            ctx = ssl.create_default_context()
            sock = ctx.wrap_socket(raw_sock, server_hostname=host)
        else:
            sock = raw_sock
        try:
            ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
            req = (
                f"GET {path} HTTP/1.1\r\n"
                f"Host: {host}\r\n"
                f"Upgrade: websocket\r\n"
                f"Connection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {ws_key}\r\n"
                f"Sec-WebSocket-Version: 13\r\n"
                f"X-API-Key: {api_key}\r\n"
                f"User-Agent: tenelis-python-sdk/0.1.0\r\n\r\n"
            )
            sock.sendall(req.encode("ascii"))
            buf = b""
            while b"\r\n\r\n" not in buf:
                chunk = sock.recv(4096)
                if not chunk:
                    raise RuntimeError(f"WS handshake closed early: {buf!r}")
                buf += chunk
            hdr_bytes, buf = buf.split(b"\r\n\r\n", 1)
            status_line = hdr_bytes.split(b"\r\n", 1)[0].decode("utf-8", errors="replace")
            if "101" not in status_line:
                raise RuntimeError(f"WS upgrade failed: {status_line} ({hdr_bytes!r})")

            def send_frame(opcode: int, payload: bytes):
                mask = os.urandom(4)
                out = bytearray([0x80 | opcode])
                n = len(payload)
                if n < 126:
                    out.append(0x80 | n)
                elif n < 65536:
                    out.append(0x80 | 126)
                    out.extend(struct.pack("!H", n))
                else:
                    out.append(0x80 | 127)
                    out.extend(struct.pack("!Q", n))
                out.extend(mask)
                out.extend(bytes(b ^ mask[i & 3] for i, b in enumerate(payload)))
                sock.sendall(bytes(out))

            for txt in send_texts:
                send_frame(0x1, txt.encode("utf-8"))

            messages: list[str] = []
            deadline = time.time() + read_timeout
            sock.settimeout(1.0)
            while time.time() < deadline:
                try:
                    while len(buf) < 2:
                        c = sock.recv(4096)
                        if not c:
                            return messages
                        buf += c
                    b0, b1 = buf[0], buf[1]
                    opcode = b0 & 0x0F
                    masked = (b1 & 0x80) != 0
                    plen = b1 & 0x7F
                    idx = 2
                    if plen == 126:
                        while len(buf) < 4:
                            buf += sock.recv(4096)
                        plen = struct.unpack("!H", buf[2:4])[0]
                        idx = 4
                    elif plen == 127:
                        while len(buf) < 10:
                            buf += sock.recv(4096)
                        plen = struct.unpack("!Q", buf[2:10])[0]
                        idx = 10
                    need = idx + (4 if masked else 0) + plen
                    while len(buf) < need:
                        c = sock.recv(4096)
                        if not c:
                            return messages
                        buf += c
                    if masked:
                        mkey = buf[idx : idx + 4]
                        idx += 4
                        payload = bytes(b ^ mkey[i & 3] for i, b in enumerate(buf[idx : idx + plen]))
                    else:
                        payload = buf[idx : idx + plen]
                    buf = buf[idx + plen :]
                    if opcode == 0x8:
                        break
                    if opcode == 0x9:
                        send_frame(0xA, payload)
                        continue
                    if opcode in (0x1, 0x2):
                        messages.append(payload.decode("utf-8", errors="replace"))
                except socket.timeout:
                    if messages:
                        break
            return messages
        finally:
            try:
                sock.close()
            except Exception:
                pass

    # ------------------------------------------------------------------
    # Suite 21: Live Lifecycle (info, timeout, refresh, resume, patch_scale_to_zero, run_code, spending, traces, status, tiers, keys, invoices)
    # ------------------------------------------------------------------
    def test_21_lifecycle_observability_and_billing_parity(self):
        tiers = Sandbox.compute_tiers()
        self.assertIsInstance(tiers, (dict, list))

        inv = Sandbox.billing_invoice(vat=0.19)
        self.assertIsInstance(inv, dict)
        self.assertEqual(inv.get("currency"), "EUR")

        per_sbx = Sandbox.billing_per_sandbox()
        self.assertIsInstance(per_sbx, (dict, list))

        with Sandbox.create(template="agent-4g", timeout=180, auto_pause=True) as sbx:
            meta = sbx.info()
            self.assertIsInstance(meta, dict)

            sbx.set_timeout(420)
            sbx.refresh(duration=300)

            s2z = sbx.patch_scale_to_zero(enabled=True, cooldown_seconds=240)
            self.assertIsInstance(s2z, dict)

            # Persist marker before pause, pause -> explicit resume() -> verify data survived
            sbx.fs.write("/workspace/resume_marker.txt", "survived-pause-resume")
            sbx.pause()
            time.sleep(1.0)
            resumed = sbx.resume(timeout=300)
            self.assertIsInstance(resumed, dict)
            # Re-verify file content after resume
            self.assertEqual(sbx.fs.read("/workspace/resume_marker.txt").decode(), "survived-pause-resume")

            # Stateful run_code (POST /v1/sandboxes/{id}/code/run)
            r1 = sbx.run_code("val = 19\nprint(val * 2)")
            self.assertIsInstance(r1, dict)
            ctx_id = r1.get("context_id") or ""
            self.assertIn("38", json.dumps(r1))
            if ctx_id:
                r2 = sbx.run_code("print(val + 3)", context_id=ctx_id)
                self.assertIn("22", json.dumps(r2))

            sp = sbx.spending()
            self.assertIsInstance(sp, dict)

            tr = sbx.traces()
            self.assertIsInstance(tr, (dict, list))

    # ------------------------------------------------------------------
    # Suite 22: Live Org Secrets, Registries, Images, Certificates, Services, OTEL, Checkpoints, Proxies & Backup Delete
    # ------------------------------------------------------------------
    def test_22_org_resources_certs_otel_and_deletes(self):
        # 1. Org Secrets CRUD
        sec_name = _uid("E2E_SEC").upper().replace("-", "_")
        try:
            created = Sandbox.create_secret(
                sec_name,
                "super-secret-value-123",
                description="E2E test secret",
                allowed_hosts=["postman-echo.com"],
                header_name="X-E2E-Secret",
                require_hitl_approval=False,
            )
            self.assertIsInstance(created, dict)
            listed = Sandbox.list_secrets()
            self.assertIn(sec_name, json.dumps(listed))
            self.assertNotIn("super-secret-value-123", json.dumps(listed))
            updated = Sandbox.update_secret(sec_name, description="Updated E2E secret")
            self.assertIsInstance(updated, dict)
        finally:
            _safe_cleanup(Sandbox.delete_secret, sec_name)

        # 2. Container Registries CRUD
        reg_id = None
        try:
            reg = Sandbox.create_registry(
                _uid("e2ereg"),
                provider="ghcr",
                registry_url="ghcr.io",
                username="e2e-bot",
                token="ghp_dummy_e2e_token",
            )
            reg_id = reg.get("id") or reg.get("registry", {}).get("id")
            self.assertTrue(reg_id, f"missing registry id: {reg}")
            regs = Sandbox.list_registries()
            self.assertIn(reg_id, json.dumps(regs))
        finally:
            if reg_id:
                _safe_cleanup(Sandbox.delete_registry, reg_id)

        # 3. Images list + get
        img_spec = Image.base("agent-4g", name=_uid("e2eimg")).run("echo img_parity > /tmp/img_parity.txt")
        built = Sandbox.build_image(img_spec)
        img_id = built.get("id") or built.get("image_id") or built.get("image", {}).get("id")
        imgs = Sandbox.list_images()
        self.assertIsInstance(imgs, (dict, list))
        if img_id:
            got_img = Sandbox.get_image(img_id)
            self.assertIsInstance(got_img, dict)
            self.assertIn(img_id, json.dumps(got_img))

        # 4. TLS Certificates CRUD (real self-signed cert via openssl)
        cert_id = None
        with tempfile.TemporaryDirectory() as td:
            key_p = os.path.join(td, "key.pem")
            crt_p = os.path.join(td, "cert.pem")
            subprocess.run(
                [
                    "openssl",
                    "req",
                    "-x509",
                    "-newkey",
                    "rsa:2048",
                    "-keyout",
                    key_p,
                    "-out",
                    crt_p,
                    "-days",
                    "1",
                    "-nodes",
                    "-subj",
                    "/CN=e2e-cert.example.invalid",
                ],
                check=True,
                capture_output=True,
            )
            with open(crt_p) as cf:
                cert_pem = cf.read()
            with open(key_p) as kf:
                key_pem = kf.read()
        try:
            crt = Sandbox.create_certificate(_uid("e2ecert"), "e2e-cert.example.invalid", cert_pem, key_pem)
            cert_id = crt.get("id") or crt.get("certificate", {}).get("id")
            self.assertTrue(cert_id, f"missing cert id: {crt}")
            certs = Sandbox.list_certificates()
            self.assertIn(cert_id, json.dumps(certs))
        finally:
            if cert_id:
                _safe_cleanup(Sandbox.delete_certificate, cert_id)

        # 5. OTEL Settings get/put/test (preserve original config)
        orig_otel = Sandbox.get_otel_settings()
        self.assertIsInstance(orig_otel, dict)
        try:
            put_res = Sandbox.put_otel_settings(
                enabled=False,
                endpoint="https://otel.example.invalid:4318/v1/traces",
                protocol="http/protobuf",
                headers={"X-E2E": "1"},
            )
            self.assertIsInstance(put_res, dict)
            try:
                test_res = Sandbox.test_otel_settings()
                self.assertIsInstance(test_res, dict)
            except TenelisError as err:
                # 400/502/503 expected if OTEL disabled or dummy endpoint unreachable
                self.assertIn(err.status, (400, 502, 503, 504))
        finally:
            _safe_cleanup(
                Sandbox.put_otel_settings,
                enabled=bool(orig_otel.get("enabled", False)),
                endpoint=str(orig_otel.get("endpoint") or ""),
                protocol=str(orig_otel.get("protocol") or "http/protobuf"),
            )

        # 6. Services list + Checkpoint get/delete + Backup delete + Proxy get
        prx_id = None
        try:
            prx = Sandbox.create_proxy(_uid("e2eprx"), upstream_proxy_url="http://proxy.example.invalid:8080")
            prx_id = prx.get("id") or prx.get("proxy", {}).get("id")
            if prx_id:
                got_prx = Sandbox.get_proxy(prx_id)
                self.assertIn(prx_id, json.dumps(got_prx))
        finally:
            if prx_id:
                _safe_cleanup(Sandbox.delete_proxy, prx_id)

        with Sandbox.create(template="agent-4g", timeout=180) as sbx:
            port_res = sbx.expose_public_port(8080, slug=_uid("svc"))
            port_id = port_res.get("id") or port_res.get("port_id")
            try:
                svcs = Sandbox.list_services()
                self.assertIsInstance(svcs, (dict, list))
                self.assertIn(sbx.sandbox_id, json.dumps(svcs))
            finally:
                if port_id:
                    _safe_cleanup(sbx.delete_public_port, port_id)

            cp = sbx.checkpoint("e2e-cp-del")
            cp_id = cp.get("id") or cp.get("checkpoint_id") or cp.get("checkpoint", {}).get("id")
            self.assertTrue(cp_id)
            got_cp = Sandbox.get_checkpoint(cp_id)
            self.assertIn(cp_id, json.dumps(got_cp))
            del_cp = Sandbox.delete_checkpoint(cp_id)
            self.assertIsInstance(del_cp, dict)

            bkp = sbx.create_backup(slot="on_demand")
            bkp_id = bkp.get("id") or bkp.get("backup_id") or bkp.get("backup", {}).get("id")
            self.assertTrue(bkp_id)
            del_bkp = sbx.delete_backup(bkp_id)
            self.assertIsInstance(del_bkp, dict)

    # ------------------------------------------------------------------
    # Suite 23: Live Agent Harness CRUD + SSE, In-Sandbox MCP RPC, Managed Services & Android 14
    # ------------------------------------------------------------------
    def test_23_agent_harness_mcp_managed_and_android_parity(self):
        # Managed Brave search + MCP proxies (live endpoint verification — may return 400/402/502/503 if provider key not configured)
        for fn in (
            lambda: Sandbox.brave_search("tenelis firecracker", count=2, method="GET"),
            lambda: Sandbox.brave_search("tenelis firecracker", count=2, method="POST"),
            lambda: Sandbox.composio_mcp("tools/list"),
            lambda: Sandbox.tools_mcp("tools/list"),
        ):
            try:
                res = fn()
                self.assertIsInstance(res, dict)
            except TenelisError as err:
                self.assertIn(err.status, (400, 401, 402, 403, 502, 503), f"unexpected error: {err}")

        with Sandbox.create(template="agent-4g", timeout=240) as sbx:
            # Integrations catalog + delete (expect 404 for nonexistent conn_id)
            cat = sbx.integrations_catalog(query="github")
            self.assertIsInstance(cat, (dict, list))
            try:
                sbx.delete_integration("conn_nonexistent_e2e")
            except TenelisError as err:
                self.assertIn(err.status, (400, 404))

            # In-sandbox MCP RPC (POST /v1/sandboxes/{id}/mcp)
            mcp_cfg = sbx.configure_mcp(include_builtins=True)
            mcp_tok = mcp_cfg.get("mcp_token") or mcp_cfg.get("token")
            rpc_res = sbx.mcp_rpc("tools/list", mcp_token=mcp_tok)
            self.assertIsInstance(rpc_res, dict)

            # Agent harness full CRUD + SSE stream
            try:
                ah = sbx.agent_health()
                self.assertIsInstance(ah, dict)
            except TenelisError as err:
                self.assertIn(err.status, (404, 502, 503))
            try:
                am = sbx.agent_models()
                self.assertIsInstance(am, (dict, list))
            except TenelisError as err:
                self.assertIn(err.status, (404, 502, 503))

            sess = sbx.create_agent_session(title="E2E Session", model="claude-sonnet-4", channel="api")
            sess_id = sess.get("id") or sess.get("session_id") or sess.get("session", {}).get("id")
            self.assertTrue(sess_id, f"missing session id: {sess}")
            try:
                got_s = sbx.get_agent_session(sess_id)
                self.assertIn(sess_id, json.dumps(got_s))
                patched_s = sbx.patch_agent_session(sess_id, title="E2E Session Renamed")
                self.assertIsInstance(patched_s, dict)
                sbx.steer_session(sess_id, "focus on tests", author="e2e-human", mode="steer")
                steers = sbx.list_session_steering(sess_id)
                self.assertIn("focus on tests", json.dumps(steers))

                # Real live SSE connection to session stream (read 1 event or short timeout)
                got_sse = []
                def _consume_sse():
                    try:
                        for ev in sbx.stream_agent_session(sess_id, participant="e2e-viewer", role="human", timeout=4):
                            got_sse.append(ev)
                            if len(got_sse) >= 1:
                                break
                    except Exception:
                        pass
                t = threading.Thread(target=_consume_sse, daemon=True)
                t.start()
                time.sleep(0.6)
                sbx.steer_session(sess_id, "sse-ping", author="e2e-human", mode="steer")
                t.join(timeout=6)
                self.assertGreaterEqual(len(got_sse), 1, "expected at least 1 live SSE event from stream_agent_session")

                # Reconnect endpoint (nonexistent stream id should return 404 or clean SSE)
                try:
                    list(sbx.reconnect_agent_stream("str_nonexistent_e2e", timeout=3))
                except (urllib.error.HTTPError, TenelisError) as err:
                    code = getattr(err, "code", None) or getattr(err, "status", None)
                    self.assertIn(code, (400, 404))
            finally:
                _safe_cleanup(sbx.delete_agent_session, sess_id)

            # Android swipe + screen live contract check (may be disabled under GW-C1 security gate)
            try:
                sbx.android_swipe(100, 300, 100, 100, duration_ms=200)
            except TenelisError as err:
                self.assertIn(err.status, (400, 404, 502, 503))
            try:
                scr = sbx.android_screen()
                self.assertIn("<html", scr.lower())
            except TenelisError as err:
                self.assertIn(err.status, (400, 404, 502, 503))

    # ------------------------------------------------------------------
    # Suite 24: Live Serverless Functions, Batch, Crons, Workflows, Task Queues, Queues & Dicts FULL CRUD
    # ------------------------------------------------------------------
    def test_24_serverless_workflows_batch_crons_taskqueues_crud(self):
        app = TenelisApp(_uid("e2ecrud"), api_url=API_URL, api_key=API_KEY)

        @app.function(template="agent-4g", schedule=Cron("0 0 1 1 *"))
        def add_one(x: int = 0) -> int:
            return int(x) + 1

        @app.workflow(template="agent-4g")
        def sample_wf(x: int) -> dict:
            return {"doubled": int(x) * 2}

        @app.task_queue(template="agent-4g", autoscaler=QueueDepthAutoscaler(min_containers=0, max_containers=2))
        def sample_tq(payload: dict) -> dict:
            return {"ok": True, "echo": payload}

        fn_id = cron_id = wf_id = tq_id = None
        q_name = _uid("e2eqlist")
        d_name = _uid("e2edlist")
        q = d = None
        try:
            # Functions CRUD
            fn_dep = add_one.deploy()
            fn_id = add_one.function_id
            cron_id = add_one.cron_id
            self.assertTrue(fn_id)
            self.assertIn(fn_id, json.dumps(TenelisApp.list_functions()))
            self.assertIn(fn_id, json.dumps(TenelisApp.get_function(fn_id)))
            self.assertIn(fn_id, json.dumps(add_one.get()))

            # Batch list / get / results / cancel
            batch = add_one.spawn_map([1, 2, 3], concurrency=2)
            bat_id = batch["id"]
            self.assertIn(bat_id, json.dumps(TenelisApp.list_batches()))
            self.assertIn(bat_id, json.dumps(TenelisApp.get_batch(bat_id)))
            # Wait briefly then check results + test cancel on another batch
            deadline = time.time() + 90
            while time.time() < deadline:
                st = TenelisApp.get_batch(bat_id)
                if st.get("status") in ("completed", "partial_failure", "cancelled"):
                    break
                time.sleep(0.5)
            res_b = TenelisApp.get_batch_results(bat_id)
            self.assertIsInstance(res_b, (dict, list))

            batch2 = add_one.spawn_map(list(range(10)), concurrency=1)
            cancel_b = TenelisApp.cancel_batch(batch2["id"])
            self.assertIsInstance(cancel_b, dict)

            # Crons list / update / trigger / runs / delete
            self.assertTrue(cron_id)
            self.assertIn(cron_id, json.dumps(TenelisApp.list_crons()))
            upd_c = TenelisApp.update_cron(cron_id, schedule="0 12 1 1 *", timezone="UTC", enabled=False)
            self.assertIsInstance(upd_c, dict)
            trig_c = TenelisApp.trigger_cron(cron_id)
            self.assertIsInstance(trig_c, dict)
            runs_c = TenelisApp.list_cron_runs(cron_id)
            self.assertIsInstance(runs_c, (dict, list))
            del_c = TenelisApp.delete_cron(cron_id)
            self.assertIsInstance(del_c, dict)
            cron_id = None

            # Workflows list / get / list_runs / cancel_run / delete
            sample_wf.deploy()
            wf_id = sample_wf.workflow_id
            self.assertTrue(wf_id)
            self.assertIn(wf_id, json.dumps(TenelisApp.list_workflows()))
            self.assertIn(wf_id, json.dumps(TenelisApp.get_workflow(wf_id)))
            self.assertIn(wf_id, json.dumps(sample_wf.get()))
            run_obj = sample_wf.start(7, wait=False)
            run_id = run_obj.get("id") or run_obj.get("run_id")
            self.assertTrue(run_id)
            self.assertIn(run_id, json.dumps(sample_wf.list_runs()))
            self.assertIn(run_id, json.dumps(TenelisApp.list_workflow_runs(wf_id)))
            try:
                sample_wf.cancel_run(run_id)
            except TenelisError as err:
                # May already be completed by the time cancel arrives
                self.assertIn(err.status, (400, 409))
            sample_wf.delete()
            wf_id = None

            # Task Queues list / get / delete
            sample_tq.deploy()
            tq_id = sample_tq.queue_id
            self.assertTrue(tq_id)
            self.assertIn(tq_id, json.dumps(TenelisApp.list_task_queues()))
            self.assertIn(tq_id, json.dumps(TenelisApp.get_task_queue(tq_id)))
            self.assertIn(tq_id, json.dumps(sample_tq.get()))
            sample_tq.delete()
            tq_id = None

            # Queues.list() and Dict.list()
            q = Queue.from_name(q_name)
            d = Dict.from_name(d_name)
            self.assertIn(q_name, json.dumps(Queue.list()))
            self.assertIn(d_name, json.dumps(Dict.list()))

            add_one.delete()
            fn_id = None
        finally:
            if cron_id:
                _safe_cleanup(TenelisApp.delete_cron, cron_id)
            if fn_id:
                _safe_cleanup(TenelisApp.delete_function, fn_id)
            if wf_id:
                _safe_cleanup(TenelisApp.delete_workflow, wf_id)
            if tq_id:
                _safe_cleanup(TenelisApp.delete_task_queue, tq_id)
            if q:
                _safe_cleanup(q.delete)
            if d:
                _safe_cleanup(d.delete)

    # ------------------------------------------------------------------
    # Suite 25: Live Agentic Auth (fleet, pools, abuse, metrics and platform billing are console-only)
    # ------------------------------------------------------------------
    def test_25_agentic_auth(self):
        # 1. Agentic Auth endpoints (WorkOS Agent Identity / Claim / OAuth2)
        ident = Sandbox.register_agent_identity(kind="anonymous", name=_uid("e2e-agent"), api_url=API_URL)
        self.assertIsInstance(ident, dict)
        claim_tok = ident.get("claim_token") or ""
        if claim_tok:
            try:
                cs = Sandbox.start_agent_claim(claim_tok, kind="email", login_hint=f"{_uid('claim')}@example.invalid", api_url=API_URL)
                self.assertIsInstance(cs, dict)
            except TenelisError as err:
                self.assertIn(err.status, (400, 401, 404, 502, 503))
            try:
                Sandbox.complete_agent_claim(claim_tok, "000000", api_url=API_URL)
            except TenelisError as err:
                self.assertIn(err.status, (400, 401, 404))
        try:
            Sandbox.exchange_oauth_token("invalid.jwt.assertion", api_url=API_URL)
        except TenelisError as err:
            self.assertIn(err.status, (400, 401))

    # ------------------------------------------------------------------
    # Suite 26: Deep Branching, Multi-Generation Checkpoints & Full File/SQLite Restore
    # ------------------------------------------------------------------
    def test_26_deep_branching_and_file_restore(self):
        branch_ids: list[str] = []
        with Sandbox.create(template="agent-4g", timeout=300) as parent:
            # Build rich state: nested files + binary blob + SQLite DB
            setup_script = (
                "mkdir -p /workspace/app/data /workspace/app/sub && "
                "python3 -c '"
                "import sqlite3, os, hashlib; "
                "open(\"/workspace/app/config.json\", \"w\").write(\"{\\\"ver\\\": 1}\"); "
                "open(\"/workspace/app/data/blob.bin\", \"wb\").write(bytes(range(256)) * 2048); "
                "con = sqlite3.connect(\"/workspace/app/data/state.db\"); "
                "con.execute(\"CREATE TABLE kv(k TEXT PRIMARY KEY, v TEXT)\"); "
                "con.executemany(\"INSERT INTO kv VALUES(?,?)\", [(f\"k{i}\", f\"v{i}\") for i in range(50)]); "
                "con.commit(); con.close()' && "
                "sha256sum /workspace/app/config.json /workspace/app/data/blob.bin /workspace/app/data/state.db"
            )
            r0 = parent.exec(setup_script)
            self.assertEqual(r0["exit_code"], 0, r0)
            v1_hashes = r0["stdout"].strip()

            cp1 = parent.checkpoint("v1-clean", description="clean sqlite + 512KB binary")
            cp1_id = cp1.get("id") or cp1.get("checkpoint_id") or cp1.get("checkpoint", {}).get("id")
            self.assertTrue(cp1_id)

            # Mutate + delete files + corrupt DB
            r_mut = parent.exec(
                "rm -f /workspace/app/data/blob.bin && "
                "echo 'CORRUPTED' > /workspace/app/config.json && "
                "echo 'extra_junk' > /workspace/app/junk.txt && "
                "python3 -c 'import sqlite3; c=sqlite3.connect(\"/workspace/app/data/state.db\"); c.execute(\"DELETE FROM kv\"); c.commit()'"
            )
            self.assertEqual(r_mut["exit_code"], 0)
            cp2 = parent.checkpoint("v2-corrupted")
            cp2_id = cp2.get("id") or cp2.get("checkpoint_id") or cp2.get("checkpoint", {}).get("id")
            self.assertTrue(cp2_id)

            # Rollback to v1 and verify exact byte-for-byte restore + junk removed
            parent.rollback(cp1_id, clean=True)
            r_check = parent.exec(
                "test ! -e /workspace/app/junk.txt && "
                "sha256sum /workspace/app/config.json /workspace/app/data/blob.bin /workspace/app/data/state.db"
            )
            self.assertEqual(r_check["exit_code"], 0, r_check)
            self.assertEqual(r_check["stdout"].strip(), v1_hashes)

            # Branch into 3 parallel independent sandboxes from v1
            br = parent.branch(count=3, branch_names=["exp-alpha", "exp-beta", "exp-gamma"], checkpoint_id=cp1_id)
            children = br.get("branches") or br.get("sandboxes") or []
            self.assertEqual(len(children), 3, f"expected 3 branches, got: {br}")

            try:
                for idx, ch in enumerate(children):
                    cid = ch.get("sandbox_id") or ch.get("id")
                    self.assertTrue(cid)
                    branch_ids.append(cid)

                # Connect to each branch, verify exact v1 hashes, mutate uniquely, verify isolation
                for idx, cid in enumerate(branch_ids):
                    child = Sandbox.connect(cid, api_url=API_URL, api_key=API_KEY)
                    chk = child.exec("sha256sum /workspace/app/config.json /workspace/app/data/blob.bin /workspace/app/data/state.db")
                    self.assertEqual(chk["stdout"].strip(), v1_hashes, f"branch {idx} hash mismatch")
                    child.fs.write("/workspace/app/branch_id.txt", f"branch-{idx}")

                # Verify branch 0 did NOT bleed into branch 1 or 2 or parent
                for idx, cid in enumerate(branch_ids):
                    child = Sandbox.connect(cid, api_url=API_URL, api_key=API_KEY)
                    self.assertEqual(child.fs.read("/workspace/app/branch_id.txt").decode(), f"branch-{idx}")
                self.assertEqual(parent.exec("test ! -e /workspace/app/branch_id.txt")["exit_code"], 0)

                # Timeline shows checkpoints & branches
                tl = parent.timeline()
                self.assertIsInstance(tl, dict)
                self.assertIn(cp1_id, json.dumps(tl))
            finally:
                for cid in branch_ids:
                    _safe_cleanup(
                        _http_json,
                        "DELETE",
                        f"{API_URL}/sandboxes/{cid}",
                        API_KEY,
                    )

    # ------------------------------------------------------------------
    # Suite 27: Move Data Across Images, Volume Dumps (Export/Import), Archives, Backups & Snapshots
    # ------------------------------------------------------------------
    def test_27_move_data_across_images_dumps_volumes_archives_backups_snapshots(self):
        vol1_id = vol2_id = arch_id = snap_id = None
        sbx_a = sbx_b = sbx_c = sbx_d = None
        try:
            # 1. Build a custom image with baked-in seed artifact
            img_name = _uid("data-img")
            img_spec = Image.base("agent-4g", name=img_name).run(
                "mkdir -p /workspace/seed && echo 'baked-in-image-v1' > /workspace/seed/origin.txt"
            )
            img_res = Sandbox.build_image(img_spec)
            img_id = img_res.get("id") or img_res.get("image_id") or img_res.get("image", {}).get("id")
            self.assertTrue(img_id, f"image build failed: {img_res}")
            self.assertIn(img_id, json.dumps(Sandbox.get_image(img_id)))

            # 2. Create two persistent volumes
            v1 = Sandbox.create_volume(_uid("srcvol"), size_mb=256)
            v2 = Sandbox.create_volume(_uid("dstvol"), size_mb=256)
            vol1_id, vol2_id = v1["id"], v2["id"]

            # 3. Sandbox A generates a 1 MiB deterministic payload + SHA-256 manifest in /workspace AND /data (vol1)
            sbx_a = Sandbox.create(
                template="agent-4g",
                timeout=300,
                volumes=[VolumeMount(volume_id=vol1_id, mount_path="/data")],
            )
            payload_bytes = (b"TENELIS-DATA-MOVE-BLOCK-" * 43690)[:1048576]  # exact 1 MiB
            expected_sha = hashlib.sha256(payload_bytes).hexdigest()
            sbx_a.fs.write("/workspace/dataset.bin", payload_bytes)
            sbx_a.fs.write("/workspace/manifest.json", json.dumps({"sha256": expected_sha, "size": len(payload_bytes)}))
            r_cp = sbx_a.exec("cp /workspace/dataset.bin /data/dataset.bin && cp /workspace/manifest.json /data/manifest.json")
            self.assertEqual(r_cp["exit_code"], 0)
            sbx_a.sync_volumes()

            # HOP 1: Export tar.gz dump from Volume 1 -> Import dump into Volume 2 -> Mount into Sandbox B
            dump_tar_gz = Sandbox.export_volume(vol1_id)
            self.assertGreater(len(dump_tar_gz), 100)
            Sandbox.import_volume(vol2_id, dump_tar_gz)

            sbx_b = Sandbox.create(
                template="agent-4g",
                timeout=300,
                volumes=[VolumeMount(volume_id=vol2_id, mount_path="/imported", read_only=True)],
            )
            r_b = sbx_b.exec("sha256sum /imported/dataset.bin")
            self.assertEqual(r_b["exit_code"], 0, r_b)
            self.assertIn(expected_sha, r_b["stdout"])

            # HOP 2: Workspace Archive from Sandbox A -> Restore into fresh Sandbox C
            arch = sbx_a.archive(workspace_path="/workspace")
            arch_id = arch.get("id") or arch.get("archive_id") or arch.get("archive", {}).get("id")
            self.assertTrue(arch_id)
            restored = Sandbox.restore_archive(arch_id)
            c_sid = restored.get("sandbox_id") or restored.get("sandboxID") or restored.get("id")
            self.assertTrue(c_sid, f"restore_archive missing sandbox_id: {restored}")
            sbx_c = Sandbox.connect(c_sid, api_url=API_URL, api_key=API_KEY)
            r_c = sbx_c.exec("sha256sum /workspace/dataset.bin")
            self.assertEqual(r_c["exit_code"], 0, r_c)
            self.assertIn(expected_sha, r_c["stdout"])

            # HOP 3: Backup Sandbox C (post-archive VM!) -> Wipe /workspace/dataset.bin -> Restore Backup -> Verify exact SHA-256
            bkp = sbx_c.create_backup(slot="on_demand", workspace_path="/workspace")
            bkp_id = bkp.get("id") or bkp.get("backup_id") or bkp.get("backup", {}).get("id")
            self.assertTrue(bkp_id)
            sbx_c.exec("rm -f /workspace/dataset.bin")
            self.assertNotEqual(sbx_c.exec("test -f /workspace/dataset.bin")["exit_code"], 0)
            sbx_c.restore_backup(bkp_id)
            r_bkp = sbx_c.exec("sha256sum /workspace/dataset.bin")
            self.assertEqual(r_bkp["exit_code"], 0, r_bkp)
            self.assertIn(expected_sha, r_bkp["stdout"])

            # HOP 4: Memory Snapshot from Sandbox C -> Spawn Clone Sandbox D -> Verify exact SHA-256
            snap = sbx_c.create_snapshot(name=_uid("datasnap"))
            snap_id = snap.get("id") or snap.get("snapshot_id") or snap.get("snapshot", {}).get("id")
            self.assertTrue(snap_id)
            sbx_d = Sandbox.spawn_from_snapshot(snap_id, timeout=300)
            r_d = sbx_d.exec("sha256sum /workspace/dataset.bin")
            self.assertEqual(r_d["exit_code"], 0, r_d)
            self.assertIn(expected_sha, r_d["stdout"])
        finally:
            for s in (sbx_d, sbx_c, sbx_b, sbx_a):
                if s is not None:
                    _safe_cleanup(s.kill, sync_volumes=False)
            if snap_id:
                _safe_cleanup(Sandbox.delete_snapshot, snap_id)
            if arch_id:
                _safe_cleanup(Sandbox.delete_archive, arch_id)
            if vol2_id:
                _safe_cleanup(Sandbox.delete_volume, vol2_id)
            if vol1_id:
                _safe_cleanup(Sandbox.delete_volume, vol1_id)

    # ------------------------------------------------------------------
    # Suite 28: Shared Connections Between Processes & Sandboxes (Mesh HTTP/TCP Proxy, Sessions, Live WS PTY & Exec)
    # ------------------------------------------------------------------
    def test_28_shared_connections_mesh_sessions_and_live_websockets(self):
        srv_name = _uid("mesh-srv")
        cli_name = _uid("mesh-cli")
        with (
            Sandbox.create(template="agent-4g", timeout=300) as sbx_srv,
            Sandbox.create(template="agent-4g", timeout=300) as sbx_cli,
        ):
            # Configure private tenant mesh exposing HTTP (18080) & raw TCP (18081) on sbx_srv
            sbx_srv.set_mesh(name=srv_name, exposed_ports=[18080, 18081], enabled=True)
            sbx_cli.set_mesh(name=cli_name, exposed_ports=[], enabled=True)

            # Start dual HTTP + raw TCP server inside a persistent process session on sbx_srv
            srv_code = """
import http.server, json, socket, threading

state = {"hits": 0, "items": []}

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        state["hits"] += 1
        body = json.dumps({"path": self.path, "hits": state["hits"], "items": state["items"]}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(n).decode() if n else "{}"
        state["hits"] += 1
        state["items"].append(raw)
        body = json.dumps({"path": self.path, "stored": raw, "count": len(state["items"])}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

def tcp_srv():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", 18081))
    s.listen(16)
    while True:
        c, _ = s.accept()
        data = c.recv(4096)
        c.sendall(b"TCP-ECHO:" + data)
        c.close()

threading.Thread(target=tcp_srv, daemon=True).start()
http.server.ThreadingHTTPServer(("0.0.0.0", 18080), H).serve_forever()
"""
            sbx_srv.fs.write("/workspace/mesh_srv.py", srv_code)
            sess_srv = sbx_srv.sessions.create("srv-sess")
            self.assertIsInstance(sess_srv, dict)
            cmd_srv = sbx_srv.sessions.exec("srv-sess", "python3 /workspace/mesh_srv.py", async_mode=True)
            self.assertIsInstance(cmd_srv, dict)
            time.sleep(1.2)

            # 1. Mesh HTTP Proxy: GET root, POST root, POST subpath, GET subpath (shared server state!)
            g_root = json.loads(Sandbox.mesh_proxy(srv_name, 18080).decode())
            self.assertEqual(g_root["hits"], 1)
            p_root = json.loads(Sandbox.mesh_proxy(srv_name, 18080, method="POST", body={"msg": "root"}).decode())
            self.assertEqual(p_root["count"], 1)
            p_sub = json.loads(Sandbox.mesh_proxy(srv_name, 18080, "api/items", method="POST", body={"msg": "sub"}).decode())
            self.assertEqual(p_sub["count"], 2)
            g_sub = json.loads(Sandbox.mesh_proxy(srv_name, 18080, "api/items").decode())
            self.assertEqual(g_sub["hits"], 4)
            self.assertEqual(len(g_sub["items"]), 2)

            # 2. Mesh raw TCP Connect (POST /v1/mesh/connect/{peer}/{port})
            tcp_res = Sandbox.mesh_connect(srv_name, 18081, payload_text="hello-tcp-mesh")
            self.assertIn("TCP-ECHO:hello-tcp-mesh", json.dumps(tcp_res))

            # 3. Shared connection across processes inside the SAME sandbox (Session 2 talks to Session 1's socket)
            sbx_srv.sessions.create("worker-sess")
            w_out = sbx_srv.sessions.exec(
                "worker-sess",
                "python3 -c 'import urllib.request; print(urllib.request.urlopen(\"http://127.0.0.1:18080/from-session-2\").read().decode())'",
                async_mode=False,
            )
            self.assertIn("from-session-2", json.dumps(w_out))
            self.assertIn("5", json.dumps(w_out))

            # 4. Sync /etc/hosts in sbx_cli and resolve peer via mesh DNS
            sbx_cli.sync_mesh_hosts()
            dns = Sandbox.mesh_dns(srv_name)
            self.assertIn(srv_name, json.dumps(dns))

            # 5. Live WebSocket Exec (GET /v1/sandboxes/{id}/exec/ws)
            exec_ws_msgs = self._ws_exchange(
                sbx_cli.exec_ws_url("echo ws_exec_live_ok"),
                API_KEY,
                send_texts=[],
                read_timeout=8.0,
            )
            self.assertIn("ws_exec_live_ok", "".join(exec_ws_msgs), f"exec/ws output: {exec_ws_msgs}")

            # 6. Live WebSocket Interactive PTY Terminal (GET /v1/sandboxes/{id}/terminal)
            term_ws_msgs = self._ws_exchange(
                sbx_cli.terminal_ws_url(cols=80, rows=24),
                API_KEY,
                send_texts=[json.dumps({"type": "input", "data": "echo ws_pty_live_ok\nexit\n"})],
                read_timeout=8.0,
            )
            self.assertIn("ws_pty_live_ok", "".join(term_ws_msgs), f"terminal ws output: {term_ws_msgs}")

    # ------------------------------------------------------------------
    # Suite 29: High-Scale Sandbox Stress Test (200 Real Firecracker Sandboxes in Concurrent Waves)
    # ------------------------------------------------------------------
    def test_29_spawn_200_real_sandboxes_in_concurrent_waves(self):
        total_sandboxes = int(os.environ.get("TENELIS_STRESS_COUNT", "200"))
        wave_size = int(os.environ.get("TENELIS_STRESS_WAVE", "20"))

        created_ids: list[str] = []
        latencies: list[float] = []
        errors: list[str] = []
        lock = threading.Lock()

        def _spawn_exec_kill(idx: int):
            t0 = time.time()
            sbx = None
            try:
                sbx = Sandbox.create(
                    template="agent-4g",
                    timeout=120,
                    auto_pause=False,
                    metadata={"suite": "stress200", "idx": str(idx)},
                )
                dt = time.time() - t0
                res = sbx.exec(f"echo stress-ok-{idx}")
                if res.get("exit_code") != 0 or f"stress-ok-{idx}" not in res.get("stdout", ""):
                    raise RuntimeError(f"exec mismatch on sbx {sbx.sandbox_id}: {res}")
                with lock:
                    created_ids.append(sbx.sandbox_id)
                    latencies.append(dt)
            except Exception as exc:
                with lock:
                    errors.append(f"idx={idx}: {exc}")
            finally:
                if sbx is not None:
                    _safe_cleanup(sbx.kill, sync_volumes=False)

        t_start = time.time()
        waves = (total_sandboxes + wave_size - 1) // wave_size
        for w in range(waves):
            start_i = w * wave_size
            end_i = min(start_i + wave_size, total_sandboxes)
            with concurrent.futures.ThreadPoolExecutor(max_workers=wave_size) as pool:
                futs = [pool.submit(_spawn_exec_kill, i) for i in range(start_i, end_i)]
                for f in futs:
                    f.result()
        wall = time.time() - t_start

        latencies.sort()
        p50 = latencies[len(latencies) // 2] if latencies else 0.0
        p95 = latencies[int(len(latencies) * 0.95)] if latencies else 0.0
        print(
            f"\n[STRESS] spawned={len(created_ids)}/{total_sandboxes} errors={len(errors)} "
            f"wall={wall:.1f}s p50={p50:.2f}s p95={p95:.2f}s",
            flush=True,
        )
        self.assertEqual(len(errors), 0, f"stress failures ({len(errors)}/{total_sandboxes}): {errors[:10]}")
        self.assertEqual(len(set(created_ids)), total_sandboxes)

    # ------------------------------------------------------------------
    # Suite 30: True 100% Coverage — from_registry_image, close_tunnel, DurableWorkflow.send_event,
    #           TaskQueue.cancel_task & retry_task, SandboxGit.push, and Non-Admin / Cross-Tenant RBAC
    # ------------------------------------------------------------------
    def test_30_registry_image_tunnels_signals_task_ctrl_git_push_and_rbac(self):
        # 1. from_registry_image() — build from a real public OCI registry image (alpine:3.20)
        reg_img = Sandbox.from_registry_image("alpine:3.20", run=["echo oci-built > /tmp/oci.txt"])
        self.assertIsInstance(reg_img, dict)
        self.assertIn("image", reg_img)
        self.assertTrue(reg_img["image"].get("id"), f"missing registry image id: {reg_img}")

        # 2. close_tunnel() — open a live direct TCP tunnel WS to a listening server inside a VM,
        #    verify it appears in list_tunnels(), and force-close it via close_tunnel(tunnel_id)
        with Sandbox.create(template="agent-4g", timeout=240) as sbx:
            # Start a TCP listener on port 19090
            sbx.sessions.create("tun-srv")
            sbx.sessions.exec(
                "tun-srv",
                "python3 -c 'import socket,time; s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind((\"127.0.0.1\",19090)); s.listen(4); c,_=s.accept(); c.sendall(b\"TUN_OK\\n\"); time.sleep(20)'",
                async_mode=True,
            )
            time.sleep(0.8)

            tun_url = sbx.direct_tunnel_url(19090)
            u = urllib.parse.urlparse(tun_url)
            raw_sock = socket.create_connection((u.hostname, u.port or 443), timeout=15)
            ws_sock = ssl.create_default_context().wrap_socket(raw_sock, server_hostname=u.hostname)
            try:
                ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
                path = f"{u.path}?{u.query}" if u.query else u.path
                req = (
                    f"GET {path} HTTP/1.1\r\n"
                    f"Host: {u.hostname}\r\n"
                    f"Upgrade: websocket\r\n"
                    f"Connection: Upgrade\r\n"
                    f"Sec-WebSocket-Key: {ws_key}\r\n"
                    f"Sec-WebSocket-Version: 13\r\n"
                    f"X-API-Key: {API_KEY}\r\n"
                    f"User-Agent: tenelis-python-sdk/0.1.0\r\n\r\n"
                )
                ws_sock.sendall(req.encode("ascii"))
                hdr = b""
                while b"\r\n\r\n" not in hdr:
                    c = ws_sock.recv(4096)
                    if not c:
                        break
                    hdr += c
                self.assertIn(b"101", hdr.split(b"\r\n", 1)[0], f"tunnel WS upgrade failed: {hdr!r}")

                tunnels_res = sbx.list_tunnels()
                tlist = tunnels_res.get("tunnels", []) if isinstance(tunnels_res, dict) else tunnels_res
                self.assertGreaterEqual(len(tlist), 1, f"expected active tunnel in list_tunnels: {tunnels_res}")
                tid = tlist[0].get("id") or tlist[0].get("tunnel_id")
                self.assertTrue(tid, f"missing tunnel id: {tlist[0]}")
                closed = sbx.close_tunnel(tid)
                self.assertTrue(closed.get("closed"), f"close_tunnel failed: {closed}")
            finally:
                try:
                    ws_sock.close()
                except Exception:
                    pass

            # 3. SandboxGit.push() — create bare remote repo inside sandbox, clone, commit, push, verify commit on remote!
            init_bare = sbx.exec(
                "git config --global user.email 'e2e@tenelis.com' && "
                "git config --global user.name 'Tenelis E2E' && "
                "mkdir -p /workspace/remote.git && git init --bare /workspace/remote.git && "
                "git clone /workspace/remote.git /workspace/repo_init && "
                "echo initial > /workspace/repo_init/README.md && "
                "cd /workspace/repo_init && git add . && git commit -m 'init' && git push origin HEAD:main"
            )
            self.assertEqual(init_bare["exit_code"], 0, init_bare)

            clone_work = sbx.exec("git clone /workspace/remote.git /workspace/repo_work")
            self.assertEqual(clone_work["exit_code"], 0, clone_work)
            sbx.fs.write("/workspace/repo_work/pushed.txt", "pushed-via-sdk")
            sbx.git.add(files=["pushed.txt"], path="/workspace/repo_work")
            sbx.git.commit("sdk push test", path="/workspace/repo_work", author_name="Tenelis E2E", author_email="e2e@tenelis.com")
            push_res = sbx.git.push(path="/workspace/repo_work")
            self.assertIsInstance(push_res, dict)
            # Verify the commit actually landed in the bare remote repo!
            verify_push = sbx.exec("git --git-dir=/workspace/remote.git log --all --oneline")
            self.assertEqual(verify_push["exit_code"], 0, verify_push)
            self.assertIn("sdk push test", verify_push["stdout"])

        # 4. DurableWorkflow.send_event() — suspend on wait_for_event(), wake with send_event(), verify resumed output!
        app = TenelisApp(_uid("e2esig"), api_url=API_URL, api_key=API_KEY)

        @app.workflow(template="agent-4g")
        def approval_wf(order_id: str) -> dict:
            sig = wait_for_event("human_approval")
            return {"order_id": order_id, "decision": sig}

        # 5. TaskQueue.cancel_task() & TaskQueue.retry_task()
        @app.task_queue(template="agent-4g", autoscaler=QueueDepthAutoscaler(min_containers=0, max_containers=1))
        def ctrl_worker(payload: dict) -> dict:
            import time as _t
            _t.sleep(float(payload.get("sleep", 0)))
            return {"handled": payload.get("tag")}

        wf_id = tq_id = None
        try:
            approval_wf.deploy()
            wf_id = approval_wf.workflow_id
            started = approval_wf.start("ord-999", wait=False)
            run_id = started.get("id") or started.get("run_id")
            self.assertTrue(run_id, f"workflow start failed: {started}")

            # Wait until workflow suspends waiting for event
            deadline = time.time() + 60
            run_state = {}
            while time.time() < deadline:
                run_state = approval_wf.get_run(run_id)
                if run_state.get("status") in ("waiting_event", "waiting", "suspended", "completed", "failed"):
                    break
                time.sleep(0.5)
            self.assertIn(run_state.get("status"), ("waiting_event", "waiting", "suspended"), f"unexpected wf state before signal: {run_state}")

            ev_res = approval_wf.send_event(run_id, "human_approval", {"approved": True, "reviewer": "e2e-suite30"})
            self.assertIsInstance(ev_res, dict)

            # Wait for completion after external signal wakes the workflow
            deadline = time.time() + 60
            while time.time() < deadline:
                run_state = approval_wf.get_run(run_id)
                if run_state.get("status") in ("completed", "failed", "cancelled"):
                    break
                time.sleep(0.5)
            self.assertEqual(run_state.get("status"), "completed", f"workflow failed after send_event: {run_state}")
            self.assertIn("e2e-suite30", json.dumps(run_state))

            # TaskQueue cancel_task() + retry_task()
            ctrl_worker.deploy()
            tq_id = ctrl_worker.queue_id
            # Enqueue a slow task to occupy the single worker, then a second task we cancel & retry
            t1 = ctrl_worker.put({"tag": "blocker", "sleep": 4})
            t2 = ctrl_worker.put({"tag": "target", "sleep": 0})
            t2_id = t2.get("id") or t2.get("task_id")
            self.assertTrue(t2_id, f"missing task id: {t2}")
            cancelled = ctrl_worker.cancel_task(t2_id)
            self.assertIn(cancelled.get("status"), ("cancelled", "completed"), f"unexpected cancel response: {cancelled}")
            retried = ctrl_worker.retry_task(t2_id)
            self.assertIsInstance(retried, dict)
            final_t2 = ctrl_worker.wait(t2_id, timeout=90)
            self.assertEqual(final_t2.get("status"), "completed", f"retried task did not complete: {final_t2}")
            self.assertIn("target", json.dumps(final_t2))
        finally:
            if wf_id:
                _safe_cleanup(TenelisApp.delete_workflow, wf_id)
            if tq_id:
                _safe_cleanup(TenelisApp.delete_task_queue, tq_id)

        # 6. Non-Admin & Cross-Tenant RBAC Negative Security Tests
        proj_a = _uid("rbac-proj-a")
        proj_b = _uid("rbac-proj-b")
        sbx_a = None
        try:
            # Keys come from the console (the API cannot mint them): a readonly and a runner key
            # for project A and a runner key for a different project B.
            tok_ro = os.environ.get("TENELIS_TEST_READONLY_KEY")
            tok_a = os.environ.get("TENELIS_TEST_RUNNER_KEY")
            tok_b = os.environ.get("TENELIS_TEST_RUNNER_KEY_B")
            if not (tok_ro and tok_a and tok_b):
                self.skipTest("set TENELIS_TEST_READONLY_KEY, TENELIS_TEST_RUNNER_KEY and TENELIS_TEST_RUNNER_KEY_B (console-issued) for cross-tenant RBAC checks")

            # Project A runner spawns a sandbox + exposes mesh peer
            sbx_a = Sandbox.create(template="agent-4g", timeout=180, api_url=API_URL, api_key=tok_a)
            sbx_a.fs.write("/workspace/tenant_a_secret.txt", "only-project-a")
            mesh_a_name = _uid("tenant-a-peer")
            sbx_a.set_mesh(name=mesh_a_name, exposed_ports=[18080], enabled=True)

            # A) Readonly key in Project A: can read info/whoami, MUST get 403 on write/create/exec/admin
            who_ro = Sandbox.whoami(api_url=API_URL, api_key=tok_ro)
            self.assertEqual(who_ro.get("role"), "readonly")
            with self.assertRaises(TenelisError) as cm:
                Sandbox.create(template="agent-4g", timeout=60, api_url=API_URL, api_key=tok_ro)
            self.assertEqual(cm.exception.status, 403)
            with self.assertRaises(TenelisError) as cm:
                _http_json("POST", f"{API_URL}/v1/sandboxes/{sbx_a.sandbox_id}/exec", tok_ro, body={"command": "id"})
            self.assertEqual(cm.exception.status, 403)

            # B) Fleet, abuse, metrics and platform billing are console-only: not served publicly at all
            for method, path in (
                ("GET", "/v1/nodes"),
                ("GET", "/v1/pools"),
                ("GET", "/v1/abuse/status"),
                ("GET", "/v1/metrics"),
                ("GET", "/v1/alerts"),
                ("GET", f"/v1/billing/projects/{proj_b}"),
                ("GET", "/internal/v1/nodes"),
            ):
                for key in (tok_a, API_KEY):
                    with self.assertRaises(TenelisError) as cm:
                        _http_json(method, f"{API_URL}{path}", key)
                    self.assertEqual(cm.exception.status, 404, f"{method} {path} must not be public, got {cm.exception}")

            # C) Cross-tenant isolation: Project B runner MUST NOT read/exec/kill/mesh Project A's sandbox!
            for verb, path, body in (
                ("GET", f"/v1/sandboxes/{sbx_a.sandbox_id}", None),
                ("POST", f"/v1/sandboxes/{sbx_a.sandbox_id}/exec", {"command": "cat /workspace/tenant_a_secret.txt"}),
                ("GET", f"/v1/sandboxes/{sbx_a.sandbox_id}/fs/read?path=/workspace/tenant_a_secret.txt", None),
                ("DELETE", f"/v1/sandboxes/{sbx_a.sandbox_id}", None),
            ):
                with self.assertRaises(TenelisError) as cm:
                    _http_json(verb, f"{API_URL}{path}", tok_b, body=body)
                self.assertIn(cm.exception.status, (403, 404), f"cross-tenant {verb} {path} not blocked: {cm.exception}")

            with self.assertRaises(TenelisError) as cm:
                Sandbox.mesh_proxy(mesh_a_name, 18080, api_url=API_URL, api_key=tok_b)
            self.assertIn(cm.exception.status, (403, 404))

            with self.assertRaises(TenelisError) as cm:
                Sandbox.mesh_connect(mesh_a_name, 18080, payload_text="probe", api_url=API_URL, api_key=tok_b)
            self.assertIn(cm.exception.status, (403, 404))
        finally:
            if sbx_a is not None:
                _safe_cleanup(sbx_a.kill, sync_volumes=False)

    # ------------------------------------------------------------------
    # Suite 31: Live LangChain / LangGraph / DeepAgents + Zero-Secret Broker LLM Injection
    # ------------------------------------------------------------------
    def test_31_langchain_langgraph_deepagents_and_zero_secret_broker(self):
        env_keys: dict[str, str] = {}
        env_file = os.environ.get("TENELIS_LLM_ENV_FILE", "")
        if env_file and os.path.isfile(env_file):
            with open(env_file) as f:
                for line in f:
                    s = line.strip()
                    if s and not s.startswith("#") and "=" in s:
                        k, v = s.split("=", 1)
                        env_keys[k.strip()] = v.strip().strip('"').strip("'")
        for k in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "DEEPSEEK_API_KEY"):
            if os.environ.get(k):
                env_keys[k] = os.environ[k]

        openai_key = env_keys.get("OPENAI_API_KEY", "")
        anthropic_key = env_keys.get("ANTHROPIC_API_KEY", "")
        if not openai_key or not anthropic_key:
            self.skipTest("Set TENELIS_LLM_ENV_FILE or OPENAI_API_KEY + ANTHROPIC_API_KEY for live LangChain/DeepAgents tests")

        # 1. Host-side LangChain `init_chat_model` via `tenelis_chat_model` (no custom provider code!)
        os.environ["OPENAI_API_KEY"] = openai_key
        os.environ["ANTHROPIC_API_KEY"] = anthropic_key
        try:
            import langchain
        except ImportError:
            self.skipTest("Install langchain/langchain-openai/langchain-anthropic to run Suite 31")

        gpt = tenelis_chat_model("openai:gpt-6.2-sol", max_tokens=64)
        r_gpt = gpt.invoke("Reply with ONLY: TENELIS_LC_GPT62_OK")
        self.assertIn("TENELIS_LC_GPT62_OK", str(r_gpt.content))
        print("\n[LANGCHAIN LIVE] openai:gpt-6.2-sol OK", flush=True)

        claude = tenelis_chat_model("anthropic:claude-opus-5-5", max_tokens=64)
        r_claude = claude.invoke("Reply with ONLY: TENELIS_LC_OPUS55_OK")
        self.assertIn("TENELIS_LC_OPUS55_OK", str(r_claude.content))
        print("\n[LANGCHAIN LIVE] anthropic:claude-opus-5-5 OK", flush=True)

        # 2. Live DeepAgents (`create_deep_agent`) + `TenelisDeepAgentSandbox` executing real commands inside a Firecracker VM!
        agent, backend = tenelis_deep_agent(
            "anthropic:claude-opus-5-5",
            system_prompt="You are a concise assistant. Use the execute tool when asked to run a command.",
            template="agent-4g",
            timeout=180,
        )
        try:
            out = agent.invoke({"messages": [{"role": "user", "content": "Run `echo DEEPAGENT_VM_OK` in the sandbox and return its exact output."}]})
            self.assertIn("DEEPAGENT_VM_OK", json.dumps(out, default=str))
            print("\n[DEEPAGENTS/LANGGRAPH LIVE] create_deep_agent executed command inside Firecracker VM OK", flush=True)
        finally:
            _safe_cleanup(backend.close)

        # 3. Zero-Secret Broker Injection INSIDE the Firecracker VM:
        #    Real OpenAI & Anthropic keys NEVER enter the VM (placeholder env vars only);
        #    the OpenBao egress broker injects real headers on HTTPS egress!
        with Sandbox.create(
            template="agent-4g",
            timeout=180,
            allowed_domains=["api.openai.com", "api.anthropic.com"],
            secrets=[
                SecretRule.for_llm_provider("openai", openai_key),
                SecretRule.for_llm_provider("anthropic", anthropic_key),
            ],
            env_vars={
                "OPENAI_API_KEY": "tenelis-broker-injected",
                "ANTHROPIC_API_KEY": "tenelis-broker-injected",
            },
        ) as sbx:
            # Verify real keys are NOT in VM env
            env_chk = sbx.exec("env")
            self.assertNotIn(openai_key, env_chk["stdout"])
            self.assertNotIn(anthropic_key, env_chk["stdout"])

            # Call OpenAI gpt-6.2-sol and Anthropic claude-opus-5-5 directly through HTTPS_PROXY broker!
            broker_script = (
                "python3 -c '"
                "import json, urllib.request; "
                "req = urllib.request.Request(\"https://api.openai.com/v1/chat/completions\", "
                "data=json.dumps({\"model\":\"gpt-6.2-sol\",\"messages\":[{\"role\":\"user\",\"content\":\"Reply ONLY: BROKER_GPT62_OK\"}],\"max_completion_tokens\":64}).encode(), "
                "headers={\"Content-Type\":\"application/json\",\"Authorization\":\"Bearer tenelis-broker-injected\"}); "
                "r1 = json.loads(urllib.request.urlopen(req, timeout=30).read().decode()); "
                "req2 = urllib.request.Request(\"https://api.anthropic.com/v1/messages\", "
                "data=json.dumps({\"model\":\"claude-opus-5-5\",\"max_tokens\":64,\"messages\":[{\"role\":\"user\",\"content\":\"Reply ONLY: BROKER_OPUS55_OK\"}]}).encode(), "
                "headers={\"Content-Type\":\"application/json\",\"anthropic-version\":\"2023-06-01\",\"x-api-key\":\"tenelis-broker-injected\"}); "
                "r2 = json.loads(urllib.request.urlopen(req2, timeout=30).read().decode()); "
                "print(r1[\"choices\"][0][\"message\"][\"content\"], r2[\"content\"][0][\"text\"])'"
            )
            res = sbx.exec(broker_script)
            self.assertEqual(res["exit_code"], 0, res)
            self.assertIn("BROKER_GPT62_OK", res["stdout"])
            self.assertIn("BROKER_OPUS55_OK", res["stdout"])
            print("\n[ZERO-SECRET BROKER LLM LIVE] gpt-6.2-sol + claude-opus-5-5 inside VM without keys OK", flush=True)


if __name__ == "__main__":
    unittest.main()
