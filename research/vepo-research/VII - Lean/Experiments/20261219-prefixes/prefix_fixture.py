"""Disposable Vepo correspondence test. Nothing runs from the fixture."""
from collections import deque
from functools import cache
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile


def fixture(root,depth):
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

    if depth==1:
        a = edit(base,"aa",1)
        b = edit(base,"bb",1)
    else:
        a = edit(edit(base,"amid",2),"aa",1)
        b = edit(edit(base,"bmid",2),"bb",1)
    step = edit(edit(edit(a,"one",2),"two",1),"three",3)
    step = edit(edit(step,"four",1),"five",0)
    v("compose",step,b,"--as","far","--fail-on-conflict")
    far = pin("far",1)
    assert sorted(parents(far))==sorted([step,b])
    anchor = edit(a,"anchor",2)
    word = [anchor,far]
    assert distances(far)[a]==6 and distances(far)[base]==3
    assert observe(word)==(word,(6,base),(6,base))
    one=read("one")["delta_id"]
    two,three,four=(read(x)["delta_id"] for x in ("two","three","four"))
    def totals(w):
        ds = [distances(x) for x in w]
        return {c:sum(t[c] for t in ds) for c in set.intersection(*(set(t) for t in ds))}
    earlier=read("amid")["delta_id"]
    left=word+[one,four]
    right=word+[two,three]
    assert totals(left)==totals(right)=={a:12,earlier:16,base:15}
    extra=edit(far,"extra",3)
    domain=[base,earlier,a,b,one,two,three,four,step,far,anchor,extra]
    from itertools import product
    count=0
    for size in range(3):
        for suffix in product(domain,repeat=size):
            u,vv=left+list(suffix),right+list(suffix)
            assert observe(u)==observe(vv)
            assert totals(u)==totals(vv)
            count+=1
    print(count,"equal prefix graph observations and full totals")
    for name,w,conflict in [("left",left,False),("right",right,True)]:
        answer=v("compose",*w,"--as",name)
        print(answer)
        assert ("CONFLICT" in answer)==conflict
        assert ("1 conflicts" if conflict else "0 conflicts") in answer
        result=pin(name,0 if conflict else 2)
        assert sorted(parents(result))==sorted(w)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="prefix-key-") as folder:
        fixture(Path(folder),2)
