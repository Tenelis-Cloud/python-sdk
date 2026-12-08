"""14 — Live output, a background dev server with stdin, and an interactive terminal.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/14_live_output_background_and_terminal.py
"""

import time

from tenelis import Sandbox

with Sandbox.create(metadata={"example": "14"}) as sandbox:
    # 1. Stream a long command's output as it happens.
    sandbox.run("for i in 1 2 3; do echo step $i; sleep 0.5; done", on_stdout=lambda s: print(s, end=""))

    # 2. Start a web server in the background, use it, read its log, stop it.
    server = sandbox.run("python3 -m http.server 8000 --directory /workspace", background=True)
    time.sleep(1)
    print(sandbox.run("curl -s -o /dev/null -w '%{http_code}' localhost:8000").stdout)   # 200
    print("server log so far:", server.output().stderr.strip().splitlines()[-1:])
    server.kill()

    # 3. Talk to a process over stdin.
    calc = sandbox.commands.start("python3 -u -c 'import sys\nfor l in sys.stdin: print(eval(l))'", stdin=True)
    calc.send_stdin("6 * 7\n")
    for event in calc:
        print("calc says:", event.data.strip())   # 42
        break
    calc.kill()

    # 4. Drive a terminal like a person would.
    with sandbox.pty.create(cols=100, rows=30) as term:
        term.send("cd /tmp && echo \"I am $(whoami) in $(pwd)\"\n")
        print(term.read_until("in /tmp").decode(errors="replace").splitlines()[-1])
        # term.interact()   # uncomment to take over the terminal yourself (Ctrl+] to detach)
