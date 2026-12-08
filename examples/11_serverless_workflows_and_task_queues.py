"""11 — Serverless Functions, Durable Workflows (External Signals), Task Queues, Queues & Dicts.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/11_serverless_workflows_and_task_queues.py
"""

import time
import uuid

from tenelis import QueueDepthAutoscaler, Tenelis


def main() -> None:
    client = Tenelis()
    suffix = uuid.uuid4().hex[:6]
    app = client.app(f"demo-{suffix}")

    @app.function(template="agent-4g")
    def square(x: int) -> int:
        return int(x) * int(x)

    @app.workflow(template="agent-4g")
    def approval_flow(item: str) -> dict:
        decision = wait_for_event("approved")  # noqa: F821 — injected in workflow runtime
        return {"item": item, "decision": decision}

    @app.task_queue(
        template="agent-4g",
        autoscaler=QueueDepthAutoscaler(min_containers=0, max_containers=2),
    )
    def process_job(payload: dict) -> dict:
        return {"processed": payload.get("name")}

    q = d = None
    try:
        # 1. Serverless function remote call + parallel batch map
        square.deploy()
        print("square.remote(9) =", square.remote(9))
        print("square.map([2, 3, 4]) =", square.map([2, 3, 4], concurrency=3))

        # 2. Durable workflow suspended on external event signal
        approval_flow.deploy()
        started = approval_flow.start("deploy-v2", wait=False)
        run_id = started.get("id") or started["run_id"]
        for _ in range(60):
            st = approval_flow.get_run(run_id)
            if st.get("status") in ("waiting_event", "waiting", "suspended"):
                break
            time.sleep(0.5)
        approval_flow.send_event(run_id, "approved", {"by": "alice", "ok": True})
        for _ in range(60):
            st = approval_flow.get_run(run_id)
            if st.get("status") in ("completed", "failed"):
                break
            time.sleep(0.5)
        print("Durable workflow result:", st.get("output") or st.get("result"))

        # 3. Managed async TaskQueue
        process_job.deploy()
        job = process_job.put({"name": "invoice-42"})
        task_id = job.get("id") or job.get("task_id") or job["task"]["id"]
        done = process_job.wait(task_id, timeout=90)
        print("TaskQueue result:", done.get("result"))

        # 4. Distributed Queue & Dict
        q = client.compute.queue(f"demo-q-{suffix}")
        q.put({"hello": "queue"})
        print("Queue pop:", q.get())

        d = client.compute.dict(f"demo-d-{suffix}")
        d["greeting"] = "hello-dict"
        print("Dict get:", d["greeting"])
    finally:
        if square.function_id:
            square.delete()
        if approval_flow.workflow_id:
            approval_flow.delete()
        if process_job.queue_id:
            process_job.delete()
        if q:
            q.delete()
        if d:
            d.delete()


if __name__ == "__main__":
    main()
