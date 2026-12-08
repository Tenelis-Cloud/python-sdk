"""07 — Workspace Checkpoints, Instant Rollback & Parallel Branching.

Demonstrates:
  - Creating a clean workspace checkpoint
  - Corrupting/mutating files and rolling back byte-for-byte
  - Branching into 2 isolated parallel Firecracker VMs from a checkpoint

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/07_checkpoints_branching_and_rollback.py
"""

from tenelis import Tenelis


def main() -> None:
    client = Tenelis()
    branch_ids: list[str] = []

    with client.sandbox("agent-4g").timeout(240).start() as parent:
        parent.write("/workspace/config.json", '{"version": 1, "mode": "safe"}\n')
        cp = parent.checkpoint("v1-clean", description="Clean baseline before experiments")
        cp_id = cp.get("id") or cp.get("checkpoint_id") or cp["checkpoint"]["id"]
        print("Created checkpoint:", cp_id)

        # Mutate & break workspace
        parent.write("/workspace/config.json", "CORRUPTED!")
        parent.write("/workspace/junk.txt", "should disappear after rollback")
        print("Before rollback:", parent.read("/workspace/config.json").strip())

        # Roll back cleanly
        parent.rollback(cp_id, clean=True)
        print("After rollback:", parent.read("/workspace/config.json").strip())
        assert not parent.run("test -e /workspace/junk.txt").ok

        # Branch into 2 independent parallel sandboxes from checkpoint v1
        br = parent.branch(count=2, branch_names=["exp-fast", "exp-accurate"], checkpoint_id=cp_id)
        children = br.get("branches") or br.get("sandboxes") or []
        branch_ids = [c.get("sandbox_id") or c.get("id") for c in children]
        print("Spawned parallel branches:", branch_ids)

        try:
            for idx, cid in enumerate(branch_ids):
                child = client.sandboxes.connect(cid)
                child.write("/workspace/result.txt", f"branch-{idx}-result")
                print(f"  Branch {idx} ({cid}):", child.read("/workspace/result.txt"))

            # Verify parent remained completely isolated
            assert not parent.run("test -e /workspace/result.txt").ok
            print("Timeline checkpoints:", len(parent.timeline().get("checkpoints", [])))
        finally:
            for cid in branch_ids:
                try:
                    client.sandboxes.connect(cid).kill(sync_volumes=False)
                except Exception:
                    pass


if __name__ == "__main__":
    main()
