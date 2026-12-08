#!/usr/bin/env python3
"""Generate the sync client (``tenelis/_sync``) from the async source (``tenelis/_async``).

    python3 scripts/unasync.py          # write tenelis/_sync/*.py
    python3 scripts/unasync.py --check  # exit 1 if tenelis/_sync is out of date (CI)

The async code is the single source of truth. Token rules turn ``async def`` into ``def``, drop
``await``, map ``AsyncTransport`` to ``SyncTransport``, ``_async_helpers`` to ``_sync_helpers``,
``AsyncSandbox`` to ``Sandbox``, ``__aenter__`` to ``__enter__`` and so on. Behaviour that really
differs between the two modes (threads vs tasks, sleeping) lives in the hand-written
``_async_helpers`` / ``_sync_helpers`` and ``_transport_async`` / ``_transport_sync`` modules.
"""

from __future__ import annotations

import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "tenelis" / "_async"
DST = ROOT / "tenelis" / "_sync"

HEADER = "# This file is generated from tenelis/_async by scripts/unasync.py. Do not edit.\n"

# Order matters: longer / more specific rules first.
RULES = [
    (r"\bfrom \.\._transport_async import AsyncTransport, shared_async_transport\b", "from .._transport_sync import SyncTransport, shared_sync_transport"),
    (r"\b_transport_async\b", "_transport_sync"),
    (r"\bshared_async_transport\b", "shared_sync_transport"),
    (r"\bAsyncTransport\b", "SyncTransport"),
    (r"\bAsyncStreamResponse\b", "StreamResponse"),
    (r"\b_async_helpers\b", "_sync_helpers"),
    (r"\basynccontextmanager\b", "contextmanager"),
    (r"\bAsyncIterator\b", "Iterator"),
    (r"\bAsyncIterable\b", "Iterable"),
    (r"\bAsyncGenerator\b", "Generator"),
    (r"\bAwaitable\[([^\]]+)\]", r"\1"),
    (r"\bStopAsyncIteration\b", "StopIteration"),
    (r"\b__aenter__\b", "__enter__"),
    (r"\b__aexit__\b", "__exit__"),
    (r"\b__aiter__\b", "__iter__"),
    (r"\b__anext__\b", "__next__"),
    (r"\baiter\(", "iter("),
    (r"\banext\(", "next("),
    (r"\basync def ", "def "),
    (r"\basync with ", "with "),
    (r"\basync for ", "for "),
    (r"\bawait ", ""),
    (r"\baclose\b", "close"),
    # Class names: AsyncSandbox -> Sandbox, AsyncTenelis -> Tenelis, AsyncCommandHandle -> CommandHandle ...
    (r"\bAsync([A-Z][A-Za-z0-9_]*)", r"\1"),
    # Prose in docstrings
    (r"\basync code\b", "code"),
    (r"\bfrom async code\b", "from code"),
]


def convert(text: str) -> str:
    for pat, repl in RULES:
        text = re.sub(pat, repl, text)
    # "(x)" left behind by dropping await around a call: keep as is (valid Python).
    return HEADER + text


def main() -> int:
    check = "--check" in sys.argv
    DST.mkdir(exist_ok=True)
    outputs = {}
    for src in sorted(SRC.glob("*.py")):
        outputs[DST / src.name] = convert(src.read_text())
    tmpdir = ROOT / ".unasync-tmp"
    tmpdir.mkdir(exist_ok=True)
    try:
        for dst, text in outputs.items():
            (tmpdir / dst.name).write_text(text)
        # Format like the rest of the package so diffs stay readable.
        subprocess.run([sys.executable, "-m", "ruff", "format", "--quiet", str(tmpdir)], check=False)
        stale = []
        for dst in outputs:
            new = (tmpdir / dst.name).read_text()
            if not dst.exists() or dst.read_text() != new:
                stale.append(dst)
                if not check:
                    dst.write_text(new)
        extra = [p for p in DST.glob("*.py") if p not in outputs]
        for p in extra:
            stale.append(p)
            if not check:
                p.unlink()
    finally:
        for p in tmpdir.glob("*"):
            p.unlink()
        tmpdir.rmdir()
    if check:
        if stale:
            print("tenelis/_sync is out of date; run: python3 scripts/unasync.py")
            for p in stale:
                print("  ", p.relative_to(ROOT))
            return 1
        print("tenelis/_sync is up to date")
        return 0
    print(f"generated {len(outputs)} files in tenelis/_sync ({len(stale)} changed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
