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

    from functools import cache
    @cache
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

    a = edit(base,"aa",1)
    left = edit(a,"left",2)
    right = edit(a,"right",0)
    child = edit(left,"kid",3)
    v("compose",left,right,"--as","join")
    joint = read("join")["delta_id"]
    assert set(parents(joint))=={left,right}
    u,vv=[left,right],[left,right,left]
    def totals(w):
        ds=[distances(i) for i in w]
        return {c:sum(row[c] for row in ds) for c in set.intersection(*(set(t) for t in ds))}
    assert totals(u)=={a:2,base:4}
    assert totals(vv)=={a:3,base:6}
    from itertools import product
    for n in range(4):
        for w in product((left,right,child,joint),repeat=n):
            m,p,q=observe(u+list(w))
            mm,pp,qq=observe(vv+list(w))
            assert m==mm and q==qq and p[1]==pp[1]==a and p[0]+1==pp[0]
    print("85 suffix pairs kept the same answers. The root gap changes from 2 to 3.")
    assert observe(u+[base])[1][1]==observe(vv+[base])[1][1]==base
    print("Outside interface, root input forces root.")
    for name,w in (("short",u),("long",vv)):
        result=v("compose",*w,"--as",name)
        print(name,result,read(name))
        assert ("1 conflicts" if name=="short" else "0 conflicts") in result
        assert read(name)["content"]==("0\n" if name=="short" else "2\n")
        assert set(parents(read(name)["delta_id"]))==set(w)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="hidden-targets-") as folder:
        fixture(Path(folder))
