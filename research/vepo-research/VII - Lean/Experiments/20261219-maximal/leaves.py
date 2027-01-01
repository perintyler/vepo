"""Disposable Vepo correspondence test. Nothing runs from the fixture."""
from collections import deque
from contextlib import closing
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

    def parents(node):
        with closing(sqlite3.connect((root / ".vepo/vepo.db").as_uri() + "?mode=ro",
                             uri=True)) as db:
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

    a = edit(base, "aa", 1)
    b = edit(base, "bb", 1)
    step = edit(a, "step", 0)
    tip = edit(step, "tip", 1)
    v("compose", b, tip, "--as", "join", "--fail-on-conflict")
    join = pin("join", 1)
    assert sorted(parents(join)) == sorted([b, tip])
    assert [parents(x) for x in (base, a, b, step, tip)] == [[],[base],[base],[a],[step]]
    dx, dy = distances(a), distances(join)
    totals = {z: dx[z]+dy[z] for z in dx.keys() & dy.keys()}
    assert totals == {a: 3, base: 3}
    assert observe([a, join]) == ([join], (3,min(a,base)), None)
    print("reconstructed", totals, "winner", min(a,base))
    v("compose", a, join, "--as", "reduced", "--fail-on-conflict")
    assert pin("reduced", 1) == join
    print("maximal reduction leaves join alone")
    left = edit(a, "left", 0)
    right = edit(join, "right", 2)
    assert observe([left,right]) == ([left,right],(5,min(a,base)),(5,min(a,base)))
    print("private leaf tie",observe([left,right]))
    conflict = a < base
    for tag, x, y in [("outcome", left, right),("reverse", right, left)]:
        answer = v("compose",x,y,"--as",tag)
        print(answer)
        assert ("1 conflicts" if conflict else "0 conflicts") in answer
        assert ("CONFLICT" in answer) == conflict
        result = pin(tag, 0 if conflict else 2)
        assert sorted(parents(result)) == sorted([left,right])
    return conflict


if __name__ == "__main__":
    counts = {True: 0, False: 0}
    for _ in range(8):
        with tempfile.TemporaryDirectory(prefix="lean-leaves-") as folder:
            counts[fixture(Path(folder))] += 1
    print("8 trials, both orders, conflict counts", counts)
