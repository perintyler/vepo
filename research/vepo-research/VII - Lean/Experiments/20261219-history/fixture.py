"""Disposable Vepo correspondence test. Nothing runs from the fixture."""
from collections import deque
import json
import os
from pathlib import Path
import sqlite3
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

    def read(ref):
        return json.loads(v("read", ref, "marker", "--json"))

    def pin(ref, expected):
        r = read(ref)
        assert r["content"] == f"{expected}\n", r
        print(ref, r["delta_id"], expected)
        return r["delta_id"]

    cmd("git", "init", "-q", "-b", "main")
    (root / "marker").write_text("0\n")
    cmd("git", "add", "marker")
    oid = cmd("git", "commit-tree", cmd("git", "write-tree"), "-m", "fixture")
    cmd("git", "update-ref", "refs/heads/main", oid)
    print(v("--version"), oid)
    v("init")
    v("new", "base")
    base = pin("base", 0)

    def edit(parent, name, value):
        v("fork", parent, name)
        v("edit", name, "marker", "--expected-delta-id", parent,
          "--stdin", "-m", name, data=f"{value}\n")
        return pin(name, value)

    a = edit(base, "aa", 1)
    b = edit(base, "bb", 1)
    c = edit(a, "cc", 0)
    assert len({a, b, c, base}) == 4
    def parents(node):
        with sqlite3.connect((root / ".vepo/vepo.db").as_uri() + "?mode=ro",
                             uri=True) as db:
            return [t[0] for t in db.execute(
                "select parent_id from delta_parents where delta_id=?", (node,))]

    def distances(node):
        q, d = deque([node]), {node: 0}
        while q:
            cur = q.popleft()
            for parent in parents(cur):
                if parent not in d:
                    d[parent] = d[cur] + 1
                    q.append(parent)
        return d

    def observe(word):
        rows = {x: distances(x) for x in word}
        maxima = [x for x in rows if all(x == y or x not in rows[y] for y in rows)]

        def pick(xs):
            if len(xs) < 2:
                return None
            common = set.intersection(*(set(rows[x]) for x in xs))
            return min(((sum(rows[x][z] for x in xs), z) for z in common), default=None)

        return maxima, pick(word), pick(maxima)

    assert [parents(x) for x in (base, a, b, c)] == [[], [base], [base], [a]]
    assert observe([]) == ([], None, None)
    assert observe([a, a]) == ([a], (0, a), None)
    assert observe([a, c]) == ([c], (1, a), None)
    assert observe([b, c]) == ([b, c], (3, base), (3, base))
    assert observe([b, b, c]) == ([b, c], (4, base), (3, base))
    for name, word, value in [("ac", [a, c], 0), ("bc", [b, c], 1),
                              ("bbc", [b, b, c], 1)]:
        v("compose", *word, "--as", name, "--fail-on-conflict")
        result = pin(name, value)
        assert (result == c) == (name == "ac")
        if result != c:
            print("parents", parents(result))
            assert sorted(parents(result)) == sorted(set(word))
        print("observed DAG", observe(word))

    v("new", "isolated", "-a", "unrelated")
    isolated = pin("isolated", 0)
    assert observe([a, isolated]) == ([a, isolated], None, None)
    assert read(a)["content"] == "1\n"
    missing = v("read", a, "absent", "--json", fail=True)
    assert not missing
    v("read", "unbound-ref", "marker", "--json", fail=True)
    print("absence, independent acquisition error and duplicate controls passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="lean-vepo-") as folder:
        fixture(Path(folder))
