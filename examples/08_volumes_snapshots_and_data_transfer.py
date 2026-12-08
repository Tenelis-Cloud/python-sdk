"""08 — Persistent Volumes, Tar.gz Export/Import, Backups & Memory Snapshots.

Demonstrates moving data across sandboxes using:
  1. Persistent Volumes + offline tar.gz export/import
  2. On-demand workspace backup & restore
  3. 1-to-many Firecracker memory snapshots

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/08_volumes_snapshots_and_data_transfer.py
"""

import uuid

from tenelis import Tenelis


def main() -> None:
    client = Tenelis()
    suffix = uuid.uuid4().hex[:6]
    v1 = client.volumes.create(f"ex-src-{suffix}", size_mb=128)
    v2 = client.volumes.create(f"ex-dst-{suffix}", size_mb=128)
    snap_id = None
    sbx_clone = None

    try:
        # 1. Mount Volume 1 into Sandbox A, write data, sync back
        with client.sandbox("agent-4g").timeout(240).mount_volume(v1["id"], "/data").start() as sbx_a:
            sbx_a.write("/data/report.txt", "quarterly-metrics-v1")
            sbx_a.write("/workspace/state.txt", "live-workspace-state")
            sbx_a.sync_volumes()

            # Backup workspace -> delete file -> restore backup
            bkp = sbx_a.create_backup(slot="on_demand")
            bkp_id = bkp.get("id") or bkp.get("backup_id") or bkp["backup"]["id"]
            sbx_a.run("rm -f /workspace/state.txt", check=True)
            sbx_a.restore_backup(bkp_id)
            print("Backup restored:", sbx_a.read("/workspace/state.txt"))

            # Capture a live Firecracker memory snapshot
            snap = sbx_a.create_snapshot(name=f"ex-snap-{suffix}")
            snap_id = snap.get("id") or snap.get("snapshot_id") or snap["snapshot"]["id"]
            print("Captured memory snapshot:", snap_id)

        # 2. Export Volume 1 dump -> import into Volume 2 -> mount read-only in Sandbox B
        dump = client.volumes.export(v1["id"])
        client.volumes.import_archive(v2["id"], dump)
        with client.sandbox("agent-4g").timeout(180).mount_volume(v2["id"], "/imported", read_only=True).start() as sbx_b:
            print("Imported volume content in Sandbox B:", sbx_b.read("/imported/report.txt"))

        # 3. Spawn a brand-new sandbox directly from the memory snapshot
        sbx_clone = client.snapshots.spawn(snap_id, timeout=180)
        print("Snapshot clone content:", sbx_clone.read("/workspace/state.txt"))
    finally:
        if sbx_clone:
            sbx_clone.kill(sync_volumes=False)
        if snap_id:
            client.snapshots.delete(snap_id)
        client.volumes.delete(v2["id"])
        client.volumes.delete(v1["id"])


if __name__ == "__main__":
    main()
