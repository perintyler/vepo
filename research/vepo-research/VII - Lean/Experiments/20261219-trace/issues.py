"""Compare ordinary syntax results independently of trace capture."""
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

    from itertools import product
    base = pin("source")
    print("source", base)
    examples = {}
    for suffix, a, b in product([0, 1], "GH@", "GH@"):
        name = f"file{len(examples)}.go"
        examples[name] = f"package p\nvar {a}{b} = 1\n" + ("func (\n" if suffix else "")
    edits = [dict(path=k, content=v, expected_digest="<missing>") for k, v in examples.items()]
    v("edit", "source", "--batch", "-", "--expected-delta-id", base, data=json.dumps(edits))
    rev = pin("source")
    print("saved", rev)

    def syntax(names):
        args = ["vepo", "syntax", "--json", "--delta", rev] + list(names)
        r = subprocess.run(args, cwd=root, env=env, text=True, capture_output=True, timeout=30)
        batch, = json.loads(r.stdout)["results"]
        assert batch["delta_id"] == rev
        assert [f["path"] for f in batch["files"]] == list(names)
        assert r.returncode == int(any(f["issue"] is not None for f in batch["files"]))
        return batch["files"]

    groups = {}
    combined = syntax(examples)
    for f in combined:
        name = f["path"]
        single, = syntax([name])
        assert single == f
        mask = examples[name].replace("H", "G")
        assert groups.setdefault(mask, f["issue"]) == f["issue"]
    assert len({f["digest"] for f in combined}) == 18
    assert groups["package p\nvar GG = 1\n"] is None
    assert groups["package p\nvar @@ = 1\n"] is not None
    assert groups["package p\nvar GG = 1\nfunc (\n"] is not None
    print("18 distinct digests, 18 singleton checks, projected first issues", groups)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="vepo-issues-") as folder:
        fixture(Path(folder))
