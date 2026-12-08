"""13 — Async: run the same test suite against three Python versions in parallel.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/13_async_fan_out.py
"""

import asyncio

from tenelis import AsyncSandbox

VERSIONS = ["3.10", "3.11", "3.12"]


async def check(version: str) -> str:
    async with await AsyncSandbox.create(metadata={"example": "13", "python": version}) as sandbox:
        await sandbox.fs.write("/workspace/test_math.py", "def test_add():\n    assert 1 + 1 == 2\n")
        # uv fetches the requested interpreter; output streams live with a prefix per version.
        res = await sandbox.run(
            "curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1 && "
            f"~/.local/bin/uvx --python {version} pytest -q /workspace/test_math.py",
            timeout=300,
            on_stdout=lambda line: print(f"[{version}] {line}", end=""),
        )
        return f"Python {version}: {'passed' if res.ok else 'FAILED'}"


async def main() -> None:
    for line in await asyncio.gather(*(check(v) for v in VERSIONS)):
        print(line)


if __name__ == "__main__":
    asyncio.run(main())
