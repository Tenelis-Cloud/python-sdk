"""15 — Move data in and out fast, and react to files the sandbox writes.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/15_file_transfer_and_watch.py
"""

import os
import tempfile
import time

from tenelis import Sandbox

with Sandbox.create(metadata={"example": "15"}) as sandbox, tempfile.TemporaryDirectory() as tmp:
    # 1. A 200 MB file: uploaded as parallel parts with a progress bar, then downloaded back.
    big = os.path.join(tmp, "dataset.bin")
    with open(big, "wb") as f:
        f.write(os.urandom(200 * 1024 * 1024))
    t0 = time.perf_counter()
    sandbox.fs.upload_file(big, "/workspace/dataset.bin", on_progress=lambda done, total: print(f"\rupload {done * 100 // total}%", end=""))
    print(f"\nuploaded in {time.perf_counter() - t0:.1f}s")
    sandbox.fs.download_file("/workspace/dataset.bin", os.path.join(tmp, "copy.bin"))

    # 2. A whole project directory in one request.
    project = os.path.join(tmp, "project")
    os.makedirs(os.path.join(project, "src"))
    with open(os.path.join(project, "src", "main.py"), "w") as f:
        f.write("print('hello from the project')\n")
    sandbox.fs.upload_dir(project, "/workspace/project")
    print(sandbox.run("python3 /workspace/project/src/main.py").stdout.strip())

    # 3. Watch for outputs while a job writes them.
    produced = []
    watch = sandbox.fs.watch_dir("/workspace/out", lambda e: produced.append(e), recursive=True)
    sandbox.run("mkdir -p /workspace/out && for i in 1 2 3; do echo $i > /workspace/out/part-$i.txt; sleep 0.3; done")
    time.sleep(1)
    watch.stop()
    print("files created:", sorted({e.path for e in produced if e.type == "create"}))
    sandbox.fs.download_dir("/workspace/out", os.path.join(tmp, "out"))
    print("downloaded:", sorted(os.listdir(os.path.join(tmp, "out"))))
