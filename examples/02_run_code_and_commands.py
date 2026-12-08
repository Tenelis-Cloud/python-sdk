"""02 — Run Python code and shell commands, and handle failures.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/02_run_code_and_commands.py
"""

from tenelis import Sandbox

sandbox = Sandbox.create()  # default template: agent-4g (Ubuntu, Python 3, Node.js, git)
try:
    # Run Python code. State persists between calls, like cells in a notebook.
    response = sandbox.run_code('print("Hello World!")')
    if not response.ok:
        print(f"Error: {response.error}")
    else:
        print(response.stdout)  # Hello World!

    sandbox.run_code("import statistics\nprices = [19.99, 24.50, 22.10]")
    print("mean price:", sandbox.run_code("round(statistics.mean(prices), 2)").result)  # 22.2

    # Errors come back as a traceback instead of an exception.
    failed = sandbox.run_code("1 / 0")
    print("code failed:", failed.error.strip().splitlines()[-1])  # ZeroDivisionError: division by zero

    # Run a shell command with a working directory and a timeout (seconds).
    response = sandbox.run('echo "Hello World from exec!" && pwd', cwd="/tmp", timeout=10)
    if response.exit_code != 0:
        print(f"Error: {response.exit_code} {response.stderr}")
    else:
        print(response.stdout)

    # A non-zero exit code is returned, not raised. Use check=True to raise instead.
    missing = sandbox.run("ls /does-not-exist")
    print("exit code:", missing.exit_code, "|", missing.stderr.strip())

    # `timeout` kills a command that runs too long.
    slow = sandbox.run("sleep 30", timeout=2)
    print("timed out:", slow.timed_out)  # True

    # Per-command environment variables.
    print(sandbox.run("echo $GREETING, $USER", env={"GREETING": "Hi"}).stdout.strip())
finally:
    sandbox.kill()
