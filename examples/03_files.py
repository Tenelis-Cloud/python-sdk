"""03 — Files: upload, list, search, replace, permissions, move and delete.

Run:
    export TENELIS_API_KEY="tnl_..."
    python3 examples/03_files.py
"""

from tenelis import Sandbox

with Sandbox.create() as sandbox:
    root_dir = "/workspace"

    # Create a directory with permissions, then a file inside it.
    new_dir = f"{root_dir}/new-dir"
    sandbox.fs.mkdir(new_dir, mode="755")
    file_path = f"{new_dir}/data.txt"
    sandbox.fs.write(file_path, b"Hello, World!")

    # List a directory: FileInfo(name, path, is_dir, size, mode, mod_time, ...)
    for entry in sandbox.fs.list(new_dir):
        print("listed:", entry.name, entry.size, "bytes")

    # Search file contents (literal text; pass regex=True for a regular expression).
    for match in sandbox.fs.search("World!", root_dir):
        print(f"match: {match.path}:{match.line}: {match.text}")

    # Replace text in a file (or every file under a directory).
    result = sandbox.fs.replace("Hello, World!", "Goodbye, World!", file_path)
    print("replaced", result.replacements, "occurrence(s) in", result.files)

    # Read it back.
    print("content:", sandbox.fs.read_text(file_path))  # Goodbye, World!

    # Change permissions and inspect the file.
    sandbox.fs.chmod(file_path, "777")
    info = sandbox.fs.stat(file_path)
    print("info:", info.mode, info.owner, info.size)  # 0o777 user 15

    # Move it, then find it by name.
    new_file_path = f"{root_dir}/moved-data.txt"
    sandbox.fs.move(file_path, new_file_path)
    print("found:", sandbox.fs.find("moved-*.txt", root_dir))

    # Delete it.
    sandbox.fs.remove(new_file_path)
    print("still there?", sandbox.fs.exists(new_file_path))  # False
