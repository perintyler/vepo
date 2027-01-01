"""Disposable Vepo correspondence test. Nothing runs from the fixture."""
from collections import deque
from contextlib import closing
from itertools import product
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

    old = edit(base, "old", 1)
    a = edit(edit(old,"amid",2),"aa",0)
    b = edit(old,"bb",0)
    d = edit(edit(edit(old,"done",0),"dtwo",1),"dd",0)
    rival = edit(edit(base,"step",3),"rival",2)
    top = rival
    for i,m in enumerate((3,2,3,2)):
        top = edit(top,f"level{i}",m)
    short, long = {}, {}
    for x,tag in zip([a,b,d],"abd"):
        for ports,y,name in [(short,rival,"short"+tag),(long,top,"long"+tag)]:
            v("compose",x,y,"--as",name,"--fail-on-conflict")
            z = pin(name,2)
            assert sorted(parents(z))==sorted([x,y])
            ports[x]=z
    # Actual parent rows, including the extra common base.
    ids = [a,b,d,*short.values(),*long.values()]
    rows = {x:distances(x) for x in ids}
    assert [rows[x][old] for x in (a,b,d)]==[2,1,3]
    def raw(xs):
        common = set.intersection(*(set(rows[x]) for x in xs))
        return min((sum(rows[x][c] for x in xs),c) for c in common)
    count = 0
    for n in (2,3):
        for w in product((a,b,d),repeat=n):
            score,who = raw(w)
            for s in range(4*n):
                z = w*5
                m = (5*s)//4+1
                q = [long[x] if i<m else short[x] for i,x in enumerate(z)]
                actual = raw(q)
                expected = (len(q)+5*score,who) if score<=s else (len(q)+4*m,rival)
                assert actual==expected,(w,s,actual,expected)
                count += 1
    print("reconstructed probes",count)
    left = edit(short[a],"left",1)
    for x,tag,score,ancestor,conflict in [(b,"ab",7,old,False),(d,"ad",8,rival,True)]:
        right = edit(long[x],"right"+tag,0)
        for name,word in [(tag+"one",[left,right]),(tag+"two",[right,left])]:
            prediction = observe(word)
            assert prediction==(word,(score,ancestor),(score,ancestor)),prediction
            report = v("compose",*word,"--as",name)
            print("BFS",prediction,report)
            assert ("1 conflicts" if conflict else "0 conflicts") in report
            assert ("CONFLICT" in report)==conflict
            out = read(name)
            assert sorted(parents(out["delta_id"]))==sorted(word)
            print("output",out["delta_id"],repr(out["content"]))
            if not conflict:
                assert out["content"]=="0\n"

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-probe-") as folder:
        fixture(Path(folder))
