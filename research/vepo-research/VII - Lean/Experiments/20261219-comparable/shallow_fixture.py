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

    from itertools import product
    samples=[]
    for k in range(40):
        samples.append(edit(edit(base,f"origin{k}",10+k),f"root{k}",1))
        if max(samples)[0]>="d" and len(samples)>=2:
            break
    mask,t=min(samples),max(samples)
    assert mask<t and t[0]>='d'
    prior={}
    for keep in (0,1):
        for k in range(64):
            s=edit(t if keep else base,f"step{keep}_{k}",40+k)
            if s<t:
                j=edit(s,f"pivot{keep}_{k}",9)
                if j<s:
                    break
        assert j<s<t
        r=edit(j,f"path{keep}",1)
        def join(name,word):
            msg=v("compose",*word,"--as",name)
            node=read(name)["delta_id"]
            print(name,msg,parents(node),read(name))
            assert sorted(parents(node))==sorted(word)
            return node
        i=join(f"source{keep}",[r,s,mask]+[t]*keep)
        h=join(f"side{keep}",[j,mask]+[t]*keep)
        nodes=[j,i,h,s,r,mask,t]
        assert [read(z)["content"] for z in nodes[:3]]==["9\n","1\n","0\n"]
        matrix=[[distances(x).get(z) for z in nodes] for x in nodes[:3]]
        print("BFS",keep,matrix)
        assert matrix==[[0,None,None,1,None,None,2 if keep else None],
                        [2,0,None,1,1,1,1 if keep else None],
                        [1,None,0,2,None,1,1 if keep else None]]
        def aligned(p):
            if p is None:
                return None
            score,c=p
            return score,nodes.index(c)
        for n in range(2,6):
            for w in product(range(3),repeat=n):
                m,a,b=observe([nodes[x] for x in w])
                val=([nodes.index(x) for x in m],aligned(a),aligned(b))
                if keep:
                    assert prior[w]==val,(w,prior[w],val)
                else:
                    prior[w]=val
        w=[j,i,i,i,h,h]
        m,a,b=observe(w)
        print("boundary",keep,m,a,b)
        assert m==[i,h] and aligned(a)==((7,6) if keep else (8,0))
        assert aligned(b)==(2,5)
        for tag,word in [("less",w[:-1]),("answer",w)]:
            name=f"{tag}{keep}"
            answer=v("compose",*word,"--as",name)
            raw=aligned(observe(word)[1])
            print(name,raw,answer,read(name))
            clean=not keep and tag=="answer"
            assert ("0 conflicts" if clean else "1 conflicts") in answer
            assert read(name)["content"]==("1\n" if clean else "0\n")
            if tag=="less":
                assert raw==(6,3)
    print("short words",len(prior))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="shallow-") as folder:
        fixture(Path(folder))

