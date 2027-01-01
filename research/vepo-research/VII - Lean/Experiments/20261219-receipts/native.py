"""Disposable Vepo syntax test on complementary paths with identical bytes."""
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

    def key(i):
        return min(i, 7-i)

    def path(i):
        return f"p{i}.py"

    text = {1: "x = 1\n", 2: "x = (\n", 3: "pass\n"}
    base = pin("source")
    print("source", base)
    for lost in range(7):
        name = f"loss{lost}"
        v("fork", base, name)
        edits = [{"path": path(i), "expected_digest": "<missing>", "content": text[key(i)]}
                 for i in range(1, 7) if i != lost]
        v("edit", name, "--expected-delta-id", base, "--batch", "-", data=json.dumps(edits))
        rev = pin(name)
        print(name, rev)
        def syntax(group):
            r = subprocess.run(["vepo", "syntax", "--json", "--delta", rev,
                                *map(path, group)], cwd=root, env=env, text=True,
                               capture_output=True, timeout=30)
            result, = json.loads(r.stdout)["results"]
            assert result["delta_id"] == rev
            if result["status"] == "unavailable":
                assert r.returncode == 2 and "files" not in result
                return None, result["error"]
            assert result["status"] in {"clean", "parse_error", "ok"}
            assert r.returncode == int(result["status"] == "parse_error")
            assert [x["path"] for x in result["files"]] == list(map(path, group))
            fields = ["language", "digest", "executable", "issue"]
            return [{k: row[k] for k in fields} for row in result["files"]], None

        code, labels, hidden = 0, {}, []
        for j in range(3):
            group = [i for i in range(1, 7) if i & (1 << j)]
            files, diag = syntax(group)
            if files is None:
                code |= 1 << j
                hidden.append(diag)
                continue
            for i, label in zip(group, files):
                assert labels.setdefault(key(i), label) == label
        assert len(labels) == 3
        decoded = [None if i == code else labels[key(i)] for i in range(1, 7)]
        # Validate only after anonymous decoding. The native diagnostic names the loss.
        assert code == lost and all(path(lost) in diag for diag in hidden)
        observed = []
        for i in range(1, 7):
            files, _ = syntax([i])
            observed.append(None if files is None else files[0])
        assert observed == decoded
        assert [labels[i]["issue"] is not None for i in (1, 2, 3)] == [False, True, False]
        print("erase bits", format(code, "03b"), "suppressed", len(hidden),
              "six singleton receipts matched")
    print("21 vector calls, 42 singleton controls")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="vepo-receipts-") as folder:
        fixture(Path(folder))
