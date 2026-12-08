"""01 — Hello, sandbox: create a microVM, run a command, delete it.

Run:
    pip install tenelis
    export TENELIS_API_KEY="tnl_..."
    python3 examples/01_hello.py
"""

from tenelis import Sandbox

with Sandbox.create() as sandbox:
    result = sandbox.run('echo "Hello from Tenelis!"')
    print(result.stdout)  # Hello from Tenelis!
# Leaving the `with` block deletes the sandbox.
