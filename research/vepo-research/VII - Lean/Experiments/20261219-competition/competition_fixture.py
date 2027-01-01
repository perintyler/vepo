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

    x = edit(base,"x",1)
    child = edit(x,"kid",2)
    v("compose",child,base,"--as","ramp")
    top = read("ramp")["delta_id"]
    print("ancestor shortcut",top,parents(top))
    assert top==child
    deep = edit(child,"deep",3)
    side = edit(base,"side",4)
    v("compose",deep,side,"--as","branch")
    top = read("branch")["delta_id"]
    assert sorted(parents(top))==sorted([deep,side])
    assert distances(top)[x]==3 and distances(top)[base]==2
    u,vv=[x]*2,[x]*4
    from itertools import product
    for n in range(5):
        for w in product((x,base,child),repeat=n):
            m,p,q=observe(u+list(w))
            mm,pp,qq=observe(vv+list(w))
            assert m==mm and q==qq and p[1]==pp[1]==(base if base in w else x)
    print("121 no-fork suffix pairs agree")
    for name,w,win in (("short",u,(8,base)),("long",vv,(9,x))):
        request=w+[top]*3
        ans=observe(request)
        print(name,"BFS",ans)
        assert ans==([top],win,None)
        result=v("compose",*request,"--as",name)
        print(name,result,read(name))
        actual=read(name)
        assert sorted(parents(actual["delta_id"]))==sorted([deep,side])
        assert (actual["delta_id"]==top)==(name=="long")
        assert ("0 conflicts" if name=="short" else "1 conflicts") in result
        assert actual["content"]==("1\n" if name=="short" else "0\n")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="mutual-competition-") as folder:
        fixture(Path(folder))
