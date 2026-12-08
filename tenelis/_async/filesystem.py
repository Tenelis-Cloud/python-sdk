"""Files inside a sandbox: fast streaming transfers, batch and directory transfers, search and watch."""

from __future__ import annotations

import gzip as _gzip
import io
import os
import re
import tarfile
import tempfile
import uuid
from typing import (
    TYPE_CHECKING,
    Any,
    AsyncIterator,
    Callable,
    Dict,
    Iterable,
    List,
    Mapping,
    Optional,
    Union,
)

from .._async_helpers import (
    Background,
    gather_limited,
    iterate,
    maybe_await,
    read_chunk,
    run_in_thread,
)
from .._errors import NotFoundError, TenelisError
from .._results import FileInfo, ReplaceResult, SearchMatch, WatchEvent, WriteResult

if TYPE_CHECKING:
    from .sandbox import AsyncSandbox

#: Largest single request body; bigger uploads are split into parts (Cloudflare caps a request at 100 MB).
PART_SIZE = 64 * 1024 * 1024
#: Chunk size for streaming request bodies and progress callbacks.
STREAM_CHUNK = 1024 * 1024

ProgressCallback = Callable[[int, Optional[int]], Any]
"""``on_progress(bytes_done, total_bytes_or_None)``; may be a plain or ``async`` function."""

Data = Union[bytes, bytearray, memoryview, str, Any]


class AsyncFilesystem:
    """Files in a running sandbox. Paths are absolute (e.g. ``/workspace/data.csv``).

    Example:
        await sandbox.fs.write("/workspace/data.csv", "city,temp\\nBerlin,21\\n")
        print(await sandbox.fs.read_text("/workspace/data.csv"))
        await sandbox.fs.upload_file("model.bin", "/workspace/model.bin", on_progress=print)
    """

    def __init__(self, sandbox: "AsyncSandbox") -> None:
        self._sbx = sandbox

    @property
    def _t(self) -> Any:
        return self._sbx._t

    def _p(self, op: str) -> str:
        return f"/v1/sandboxes/{self._sbx.sandbox_id}/{op}"

    # -- reading ----------------------------------------------------------------------------
    async def read(self, path: str) -> bytes:
        """The whole file as bytes (streamed; no size limit). Use `read_stream()` for huge files."""
        buf = bytearray()
        async for chunk in self.read_stream(path):
            buf += chunk
        return bytes(buf)

    async def read_text(self, path: str, encoding: str = "utf-8") -> str:
        return (await self.read(path)).decode(encoding)

    async def read_stream(self, path: str, *, chunk_size: int = STREAM_CHUNK) -> AsyncIterator[bytes]:
        """Yield the file in chunks as it downloads (constant memory)."""
        async with self._t.stream("GET", self._p("files"), params={"path": path}, idempotent=True) as resp:
            async for chunk in resp.iter_bytes(chunk_size):
                yield chunk

    async def download_file(
        self,
        remote_path: str,
        local_path: Union[str, "os.PathLike[str]"],
        *,
        on_progress: Optional[ProgressCallback] = None,
    ) -> str:
        """Stream a sandbox file to a local path (parent directories are created); returns the local path."""
        local = os.fspath(local_path)
        tmp = local + ".part"
        f = await run_in_thread(_open_for_write, tmp)
        done = 0
        try:
            async with self._t.stream("GET", self._p("files"), params={"path": remote_path}, idempotent=True) as resp:
                total = int(resp.headers.get("Content-Length") or 0) or None
                async for chunk in resp.iter_bytes(STREAM_CHUNK):
                    await run_in_thread(f.write, chunk)
                    done += len(chunk)
                    if on_progress is not None:
                        await maybe_await(on_progress(done, total))
        finally:
            await run_in_thread(f.close)
        await run_in_thread(os.replace, tmp, local)
        return local

    # -- writing ----------------------------------------------------------------------------
    async def write(
        self,
        path: str,
        data: Data,
        *,
        on_progress: Optional[ProgressCallback] = None,
        gzip: bool = False,
        concurrency: int = 4,
    ) -> WriteResult:
        """Create or overwrite a file. ``data`` may be ``str``, ``bytes``, a file object or an iterator of bytes.

        Missing parent directories are created. Large data is split into 64 MiB parts uploaded
        in parallel (``concurrency``) with per-part retries. ``gzip=True`` compresses each part on
        the wire (useful for text). ``on_progress(sent, total)`` reports progress.
        """
        if isinstance(data, str):
            data = data.encode("utf-8")
        if isinstance(data, (bytes, bytearray, memoryview)):
            return await self._write_bytes(
                path,
                bytes(data),
                on_progress=on_progress,
                gzip=gzip,
                concurrency=concurrency,
            )
        if hasattr(data, "read"):
            return await self._write_parts(path, self._parts_from_file(data), None, on_progress, gzip)
        return await self._write_parts(path, self._parts_from_iter(data), None, on_progress, gzip)

    async def upload_file(
        self,
        local_path: Union[str, "os.PathLike[str]"],
        remote_path: str,
        *,
        on_progress: Optional[ProgressCallback] = None,
        concurrency: int = 4,
        gzip: bool = False,
    ) -> WriteResult:
        """Upload a local file of any size (parallel 64 MiB parts, resumable per part)."""
        local = os.fspath(local_path)
        total = await run_in_thread(os.path.getsize, local)
        if total <= PART_SIZE:
            data = await run_in_thread(_read_range, local, 0, total)
            return await self._write_bytes(remote_path, data, on_progress=on_progress, gzip=gzip, concurrency=1)
        state = {"done": 0}

        async def bump(n: int) -> None:
            state["done"] += n
            if on_progress is not None:
                await maybe_await(on_progress(state["done"], total))

        first = await run_in_thread(_read_range, local, 0, PART_SIZE)
        await self._put_part(remote_path, first, None, bump, gzip)
        offsets = list(range(PART_SIZE, total, PART_SIZE))

        def job(off: int) -> Callable[[], Any]:
            async def run() -> None:
                chunk = await run_in_thread(_read_range, local, off, min(PART_SIZE, total - off))
                await self._put_part(remote_path, chunk, off, bump, gzip)

            return run

        await gather_limited([job(o) for o in offsets], concurrency)
        return WriteResult(path=remote_path, bytes=total)

    async def _write_bytes(
        self,
        path: str,
        data: bytes,
        *,
        on_progress: Optional[ProgressCallback],
        gzip: bool,
        concurrency: int,
    ) -> WriteResult:
        total = len(data)
        state = {"done": 0}

        async def bump(n: int) -> None:
            state["done"] += n
            if on_progress is not None:
                await maybe_await(on_progress(state["done"], total))

        await self._put_part(path, data[:PART_SIZE], None, bump, gzip)
        if total > PART_SIZE:
            offsets = list(range(PART_SIZE, total, PART_SIZE))

            def job(off: int) -> Callable[[], Any]:
                async def run() -> None:
                    await self._put_part(path, data[off : off + PART_SIZE], off, bump, gzip)

                return run

            await gather_limited([job(o) for o in offsets], concurrency)
        return WriteResult(path=path, bytes=total)

    async def _write_parts(
        self,
        path: str,
        parts: Any,
        total: Optional[int],
        on_progress: Optional[ProgressCallback],
        gzip: bool,
    ) -> WriteResult:
        state = {"done": 0}

        async def bump(n: int) -> None:
            state["done"] += n
            if on_progress is not None:
                await maybe_await(on_progress(state["done"], total))

        offset = 0
        async for part in parts:
            await self._put_part(path, part, offset if offset else None, bump, gzip)
            offset += len(part)
        if offset == 0:
            await self._put_part(path, b"", None, bump, gzip)
        return WriteResult(path=path, bytes=offset)

    async def _parts_from_file(self, fileobj: Any) -> AsyncIterator[bytes]:
        while True:
            chunk = await read_chunk(fileobj, PART_SIZE)
            if not chunk:
                return
            yield chunk if isinstance(chunk, bytes) else chunk.encode("utf-8")

    async def _parts_from_iter(self, source: Any) -> AsyncIterator[bytes]:
        buf = bytearray()
        async for piece in iterate(source):
            buf += piece.encode("utf-8") if isinstance(piece, str) else piece
            while len(buf) >= PART_SIZE:
                yield bytes(buf[:PART_SIZE])
                del buf[:PART_SIZE]
        if buf:
            yield bytes(buf)

    async def _put_part(
        self,
        path: str,
        data: bytes,
        offset: Optional[int],
        on_sent: Callable[[int], Any],
        gzip: bool,
    ) -> None:
        """PUT one part; retried as a whole on transient errors (the body is replayable bytes)."""
        params: Dict[str, Any] = {"path": path}
        if offset is not None:
            params["offset"] = offset
        body = _gzip.compress(data, compresslevel=5) if gzip and data else data
        headers = {"Content-Type": "application/octet-stream"}
        if gzip and data:
            headers["Content-Encoding"] = "gzip"
        await self._t.request(
            "PUT",
            self._p("files"),
            params=params,
            data=body,
            headers=headers,
            idempotent=True,
            timeout=600,
        )
        await maybe_await(on_sent(len(data)))

    # -- many files and directories ---------------------------------------------------------
    async def write_many(self, files: Mapping[str, Data]) -> List[WriteResult]:
        """Write several files in one request (sent as a tar.gz). Keys are absolute sandbox paths."""
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz", compresslevel=5) as tar:
            for p, d in files.items():
                raw = d.encode("utf-8") if isinstance(d, str) else bytes(d)
                info = tarfile.TarInfo(p.lstrip("/"))
                info.size = len(raw)
                info.mode = 0o644
                tar.addfile(info, io.BytesIO(raw))
        payload = buf.getvalue()
        if len(payload) > PART_SIZE:
            out = []
            for p, d in files.items():
                out.append(await self.write(p, d))
            return out
        await self._t.request(
            "POST",
            self._p("files/archive"),
            params={"path": "/"},
            data=payload,
            headers={"Content-Type": "application/gzip"},
            timeout=600,
        )
        return [WriteResult(path=p, bytes=len(d.encode("utf-8") if isinstance(d, str) else d)) for p, d in files.items()]

    async def read_many(self, paths: Iterable[str]) -> Dict[str, bytes]:
        """Read several files in one request. Returns ``{path: bytes}`` for the files that exist."""
        wanted = [p.lstrip("/") for p in paths]
        if not wanted:
            return {}
        resp = await self._t.request(
            "GET",
            self._p("files/archive"),
            params={"path": "/", "include": wanted},
            idempotent=True,
            timeout=600,
        )
        out: Dict[str, bytes] = {}
        with tarfile.open(fileobj=io.BytesIO(resp.content), mode="r:*") as tar:
            for m in tar.getmembers():
                if m.isfile():
                    f = tar.extractfile(m)
                    if f is not None:
                        out["/" + m.name.lstrip("./")] = f.read()
        return out

    async def upload_dir(
        self,
        local_dir: Union[str, "os.PathLike[str]"],
        remote_dir: str,
        *,
        exclude: Iterable[str] = (
            ".git",
            "__pycache__",
            "node_modules",
            ".venv",
            ".DS_Store",
        ),
        on_progress: Optional[ProgressCallback] = None,
    ) -> WriteResult:
        """Upload a local directory tree into ``remote_dir`` (one tar.gz, extracted in the sandbox)."""
        archive = await run_in_thread(_make_tarball, os.fspath(local_dir), tuple(exclude))
        try:
            size = await run_in_thread(os.path.getsize, archive)
            if size <= PART_SIZE:
                data = await run_in_thread(_read_range, archive, 0, size)
                await self._t.request(
                    "POST",
                    self._p("files/archive"),
                    params={"path": remote_dir},
                    data=data,
                    headers={"Content-Type": "application/gzip"},
                    timeout=900,
                )
                if on_progress is not None:
                    await maybe_await(on_progress(size, size))
            else:
                tmp = f"/tmp/.tenelis-upload-{uuid.uuid4().hex}.tar.gz"
                await self.upload_file(archive, tmp, on_progress=on_progress)
                res = await self._sbx.run(
                    f"mkdir -p {_q(remote_dir)} && tar -xzf {_q(tmp)} -C {_q(remote_dir)}; rc=$?; rm -f {_q(tmp)}; exit $rc",
                    timeout=900,
                )
                res.raise_for_status()
            return WriteResult(path=remote_dir, bytes=size)
        finally:
            os.unlink(archive)

    async def download_dir(
        self,
        remote_dir: str,
        local_dir: Union[str, "os.PathLike[str]"],
        *,
        on_progress: Optional[ProgressCallback] = None,
    ) -> str:
        """Download ``remote_dir`` (recursively) into ``local_dir``; returns the local path."""
        local = os.fspath(local_dir)
        os.makedirs(local, exist_ok=True)
        fd, tmp = tempfile.mkstemp(suffix=".tar.gz")
        os.close(fd)
        try:
            done = 0
            async with self._t.stream(
                "GET",
                self._p("files/archive"),
                params={"path": remote_dir},
                idempotent=True,
            ) as resp:
                f = await run_in_thread(_open_for_write, tmp)
                try:
                    async for chunk in resp.iter_bytes(STREAM_CHUNK):
                        await run_in_thread(f.write, chunk)
                        done += len(chunk)
                        if on_progress is not None:
                            await maybe_await(on_progress(done, None))
                finally:
                    await run_in_thread(f.close)
            await run_in_thread(_extract_tarball, tmp, local)
        finally:
            os.unlink(tmp)
        return local

    # -- metadata and directory operations ---------------------------------------------------
    async def list(self, path: str = "/workspace") -> List[FileInfo]:
        """Entries of a directory (not recursive), sorted by name."""
        res = await self._t.call("GET", self._p("fs/list"), params={"path": path}, idempotent=True)
        return [FileInfo.from_dict(e) for e in res.get("entries", []) or []]

    async def stat(self, path: str) -> FileInfo:
        """Size, permissions, owner and modification time of one path. Raises `PathNotFoundError`."""
        return FileInfo.from_dict(await self._t.call("GET", self._p("fs/stat"), params={"path": path}, idempotent=True))

    async def exists(self, path: str) -> bool:
        try:
            await self.stat(path)
            return True
        except NotFoundError:
            return False

    async def mkdir(self, path: str, mode: Optional[str] = None) -> None:
        """Create a directory and any missing parents; ``mode`` like ``"755"`` sets its permissions."""
        await self._t.call("POST", self._p("fs/mkdir"), json={"path": path}, idempotent=True)
        if mode:
            await self.chmod(path, mode)

    async def remove(self, path: str, *, recursive: bool = False) -> None:
        """Delete a file, or a directory (``recursive=True`` for a non-empty one)."""
        await self._t.call(
            "DELETE",
            self._p("fs/delete"),
            params={"path": path, "recursive": recursive},
        )

    async def move(self, src: str, dst: str) -> None:
        """Move or rename a file or directory; missing parents of ``dst`` are created."""
        await self._t.call("POST", self._p("fs/move"), json={"from": src, "to": dst})

    async def chmod(self, path: str, mode: str, *, recursive: bool = False) -> None:
        """Set permission bits, e.g. ``chmod("/workspace/run.sh", "755")``."""
        await self._t.call(
            "POST",
            self._p("fs/chmod"),
            json={"path": path, "mode": str(mode), "recursive": recursive},
            idempotent=True,
        )

    async def find(self, pattern: str, path: str = "/workspace") -> List[str]:
        """Paths under ``path`` whose file or directory name matches a glob such as ``"*.py"``."""
        res = await self._t.call(
            "POST",
            self._p("fs/find"),
            json={"path": path, "name": pattern},
            idempotent=True,
        )
        return list(res.get("paths") or [])

    async def search(
        self,
        text: str,
        path: str = "/workspace",
        *,
        glob: str = "",
        regex: bool = False,
    ) -> List[SearchMatch]:
        """Lines containing ``text`` in files under ``path`` (a file or a directory).

        ``glob`` limits the files searched by name (e.g. ``"*.py"``); ``regex=True`` treats
        ``text`` as a Python regular expression. Skips .git, node_modules, .venv, __pycache__.
        """
        pattern = text if regex else re.escape(text)
        res = await self._t.call(
            "POST",
            self._p("fs/search"),
            json={"path": path, "pattern": pattern, "glob": glob},
            idempotent=True,
        )
        return [
            SearchMatch(
                path=m.get("file", ""),
                line=int(m.get("line", 0)),
                text=m.get("text", ""),
            )
            for m in res.get("matches", []) or []
        ]

    async def replace(
        self,
        old: str,
        new: str,
        path: str = "/workspace",
        *,
        glob: str = "",
        regex: bool = False,
    ) -> ReplaceResult:
        """Replace every occurrence of ``old`` with ``new`` in a file or in files under a directory.

        ``regex=True`` treats ``old`` as a Python regular expression (``new`` may use ``\\\\1``).
        """
        pattern = old if regex else re.escape(old)
        replacement = new if regex else new.replace("\\", "\\\\")
        res = await self._t.call(
            "POST",
            self._p("fs/replace"),
            json={
                "path": path,
                "pattern": pattern,
                "replacement": replacement,
                "glob": glob,
            },
        )
        return ReplaceResult(
            files=list(res.get("files_modified") or []),
            replacements=int(res.get("replacements", 0)),
        )

    async def presign(self, path: str, *, method: str = "GET", expires_in_seconds: int = 300) -> Dict[str, Any]:
        """A pre-signed URL to download (``GET``) or upload (``PUT``) one file without an API key."""
        return await self._t.call(
            "POST",
            self._p("fs/presign"),
            json={
                "path": path,
                "method": method.upper(),
                "expires_in_seconds": expires_in_seconds,
            },
        )

    # -- watching ---------------------------------------------------------------------------
    async def watch(self, path: str, *, recursive: bool = False, timeout: Optional[float] = None) -> AsyncIterator[WatchEvent]:
        """Yield `WatchEvent`s for changes under ``path`` until you stop iterating.

        Raises `PathNotFoundError` if ``path`` does not exist, and `TenelisError`
        if the watch breaks later (for example, the directory is deleted).

        Example:
            async for ev in sandbox.fs.watch("/workspace", recursive=True):
                print(ev.type, ev.path)
        """
        async for ev in self._t.sse(
            "GET",
            self._p("fs/watch"),
            params={"path": path, "recursive": recursive},
            timeout=timeout,
        ):
            data = ev.data if isinstance(ev.data, dict) else {}
            kind = str(data.get("type") or "")
            if kind == "error":  # the watch broke after it started (e.g. the directory was removed)
                raise TenelisError(f"watch on {path} ended: {data.get('error') or 'unknown error'}", reason="watch_failed", body=data)
            if kind and kind != "start":
                yield WatchEvent(type=kind, path=str(data.get("path") or ""))

    async def watch_dir(
        self,
        path: str,
        on_event: Callable[[WatchEvent], Any],
        *,
        recursive: bool = False,
        on_error: Optional[Callable[[BaseException], Any]] = None,
    ) -> "AsyncWatchHandle":
        """Call ``on_event(event)`` for every change under ``path`` in the background.

        Errors (a missing directory, a broken watch) go to ``on_error``.

        Returns a handle; call ``stop()`` on it to stop watching.

        Example:
            handle = await sandbox.fs.watch_dir("/workspace", lambda e: print(e.type, e.path), recursive=True)
            ...
            await handle.stop()
        """
        handle = AsyncWatchHandle(self, path, recursive, on_event, on_error)
        handle._start()
        return handle


class AsyncWatchHandle:
    """A running directory watch started by `watch_dir()`."""

    def __init__(
        self,
        fs: AsyncFilesystem,
        path: str,
        recursive: bool,
        on_event: Callable[[WatchEvent], Any],
        on_error: Optional[Callable[[BaseException], Any]],
    ) -> None:
        self._fs = fs
        self.path = path
        self._recursive = recursive
        self._on_event = on_event
        self._on_error = on_error
        self._stopped = False
        self._bg: Optional[Background] = None

    def _start(self) -> None:
        self._bg = Background(self._run)

    async def _run(self) -> None:
        try:
            async for ev in self._fs.watch(self.path, recursive=self._recursive):
                if self._stopped:
                    return
                await maybe_await(self._on_event(ev))
        except Exception as e:  # surfaced to on_error; the watch ends
            if not self._stopped and self._on_error is not None:
                await maybe_await(self._on_error(e))

    @property
    def running(self) -> bool:
        return self._bg is not None and self._bg.running

    async def stop(self) -> None:
        """Stop watching."""
        self._stopped = True
        if self._bg is not None:
            await self._bg.stop()


def _q(s: str) -> str:
    return "'" + s.replace("'", "'\"'\"'") + "'"


def _open_for_write(path: str) -> Any:
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    return open(path, "wb")


def _read_range(path: str, offset: int, size: int) -> bytes:
    with open(path, "rb") as f:
        f.seek(offset)
        return f.read(size)


def _make_tarball(local_dir: str, exclude: tuple) -> str:
    if not os.path.isdir(local_dir):
        raise TenelisError(f"not a directory: {local_dir}", reason="invalid_request")
    fd, tmp = tempfile.mkstemp(suffix=".tar.gz")
    os.close(fd)
    excl = set(exclude)

    def flt(info: tarfile.TarInfo) -> Optional[tarfile.TarInfo]:
        parts = info.name.split("/")
        return None if any(p in excl for p in parts) else info

    with tarfile.open(tmp, "w:gz", compresslevel=5) as tar:
        for name in sorted(os.listdir(local_dir)):
            if name in excl:
                continue
            tar.add(os.path.join(local_dir, name), arcname=name, filter=flt)
    return tmp


def _extract_tarball(archive: str, dest: str) -> None:
    with tarfile.open(archive, "r:*") as tar:
        try:
            tar.extractall(dest, filter="data")
        except TypeError:  # Python < 3.12 without extraction filters
            base = os.path.realpath(dest)
            for m in tar.getmembers():
                target = os.path.realpath(os.path.join(dest, m.name))
                if not target.startswith(base + os.sep) and target != base:
                    raise TenelisError(f"unsafe path in archive: {m.name}", reason="invalid_request")
            tar.extractall(dest)
