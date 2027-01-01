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

    d = 4
    sinks=sorted(edit(edit(base,f"origin{i}",10+i),f"sink{i}",1) for i in range(d+1))
    special=sinks[-1]
    def join(name,word):
        if len(word)==1:
            value=read(word[0])["content"]
            return edit(word[0],name,1 if value=="0\n" else 0)
        answer=v("compose",*word,"--as",name)
        node=read(name)["delta_id"]
        print(name,answer,node,parents(node))
        assert sorted(parents(node))==sorted(word)
        return node

    from itertools import product
    early={}
    for keep in (0,1):
        xs=[]
        for i in range(d):
            direct=[sinks[j] for j in range(d) if i!=j]
            if i>=2:
                direct.append(edit(sinks[i],f"self{keep}{i}",0))
            if keep:
                direct.append(special if i>=2 else edit(special,f"private{i}",0))
            xs.append(join(f"input{keep}{i}",direct))
        matrix=[[distances(x).get(t) for t in sinks] for x in xs]
        print("BFS",keep,matrix)
        assert matrix==[[(None if i<2 else 2) if i==j else 1 for j in range(d)]
                        +[(2 if i<2 else 1) if keep else None] for i in range(d)]
        for n in range(2,8):
            for word in product(range(d),repeat=n):
                m,r,z=observe([xs[i] for i in word])
                def aligned(p):
                    if p is None:
                        return None
                    score,c=p
                    return score,xs.index(c) if c in xs else c
                value=([xs.index(x) for x in m],aligned(r),aligned(z))
                assert r[1]!=special
                if keep:
                    assert early[word]==value
                else:
                    early[word]=value
        witness=[x for i,x in enumerate(xs) for _ in range(1 if i<2 else 3)]
        ans=observe(witness)
        print("boundary",keep,ans)
        assert ans[1]==((10,special) if keep else (11,sinks[2]))
        assert ans[2]==(5,sinks[2])
        print(v("compose",*witness,"--as",f"result{keep}"),read(f"result{keep}"))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="two-step-") as folder:
        fixture(Path(folder))
