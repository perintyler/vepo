"""Disposable syntax worlds for hidden cuts. Expose only Boolean issue replies."""
import json
import os
from pathlib import Path
import subprocess
import tempfile


def fixture(root):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("GIT_", "VEPO_"))}
    env.update(GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test",
               GIT_AUTHOR_EMAIL="test@example.invalid",
               GIT_COMMITTER_EMAIL="test@example.invalid",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_DATE="2020-01-01T00:00:00Z",
               GIT_COMMITTER_DATE="2020-01-01T00:00:00Z")

    def cmd(*args, data="", fail=False):
        p = subprocess.run(args, cwd=root, text=True, input=data, capture_output=True,
                           env=env, timeout=30)
        if bool(p.returncode) != fail:
            raise RuntimeError((args, p.returncode, p.stdout, p.stderr))
        return p.stdout.strip()

    def v(*args, **kwargs):
        return cmd("vepo", *args, **kwargs)

    cmd("git", "init", "-q", "-b", "main")
    (root / "marker").write_text("0\n")
    cmd("git", "add", "marker")
    oid = cmd("git", "commit-tree", cmd("git", "write-tree"), "-m", "fixture")
    cmd("git", "update-ref", "refs/heads/main", oid)
    print(v("--version"), oid)
    v("init")
    v("new", "source")

    def pin(ref):
        return json.loads(v("read", ref, "marker", "--json"))["delta_id"]

    base = pin("source")
    print("source", base)
    contents = ["pass\n", "x = (\n"]
    n = 6
    for bit in [0, 1]:
        for last in range(n):
            bits = [bit if i <= last else 1-bit for i in range(n)]
            name = f"cut{bit}{last}"
            v("fork", base, name)
            edits = [{"path": f"p{i}.py", "expected_digest": "<missing>", "content": contents[b]}
                     for i, b in enumerate(bits)]
            v("edit", name, "--expected-delta-id", base, "--batch", "-", data=json.dumps(edits))
            rev = pin(name)

            def query(i):
                p = subprocess.run(["vepo", "syntax", "--json", "--delta", rev, f"p{i}.py"],
                                   cwd=root, env=env, text=True, capture_output=True, timeout=30)
                result, = json.loads(p.stdout)["results"]
                assert result["delta_id"] == rev and result["status"] != "unavailable"
                file, = result["files"]
                assert file["path"] == f"p{i}.py"
                flag = int(file["issue"] is not None)
                assert p.returncode == flag
                return flag

            result, queries = locate(n, query)
            assert result == bits == [query(i) for i in range(n)]
            print(name, rev, queries, result)
            assert len(queries) == 4


def locate(n, query):
    bit = query(0)
    queries = [0]
    left = 0
    for j in reversed(range((n-1).bit_length())):
        mid = left + 2**j
        i = mid if mid < n else 0
        answer = query(i)
        queries.append(i)
        if mid < n and answer == bit:
            left = mid
    return [bit if i <= left else 1-bit for i in range(n)], queries


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="vepo-cuts-") as folder:
        fixture(Path(folder))
