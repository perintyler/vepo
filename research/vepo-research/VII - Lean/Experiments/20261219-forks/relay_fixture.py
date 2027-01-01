"""Disposable Vepo correspondence test. Nothing runs from the fixture."""
from collections import deque
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile


def fixture(root,depth,shift):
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
    (root / "marker").write_text("3\n" if shift else "0\n")
    cmd("git", "add", "marker")
    oid = cmd("git", "commit-tree", cmd("git", "write-tree"), "-m", "fixture")
    cmd("git", "update-ref", "refs/heads/main", oid)
    print(v("--version"), oid)
    v("init")
    v("new", "base")
    base = pin("base", 3 if shift else 0)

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

    if shift:
        base = edit(base,"start",0)
    if depth==1:
        a = edit(base,"aa",1)
        b = edit(base,"bb",1)
    else:
        a = edit(edit(base,"amid",2),"aa",1)
        b = edit(edit(base,"bmid",2),"bb",1)
    step = edit(edit(a,"one",2),"two",0)
    v("compose",step,b,"--as","head","--fail-on-conflict")
    head = pin("head",1)
    assert sorted(parents(head))==sorted([step,b])
    left = edit(head,"left",2)
    right = edit(head,"right",2)
    anchor = edit(a,"anchor",0)
    word = [anchor,left,right]
    assert len(set(word))==3
    assert [parents(x) for x in word]==[[a],[head],[head]]
    assert distances(head)[a]==3 and distances(head)[base]==depth+1
    expected = (8,base) if depth==1 else (9,a)
    assert observe(word)==(word,expected,expected)
    print("reduced BFS",depth,expected)
    for name,request in [("result",word),("reverse",word[::-1])]:
        answer = v("compose",*request,"--as",name)
        print(answer)
        out = read(name)
        print(out)
        conflict = shift and depth==2
        assert ("1 conflicts" if conflict else "0 conflicts") in answer
        assert ("CONFLICT" in answer)==conflict
        assert out["content"]==("3\n" if conflict else "2\n")
        assert sorted(parents(out["delta_id"]))==sorted(word)

if __name__=="__main__":
    for shift in (False,True):
        print("earlier Git marker 3",shift)
        for d in (1,2):
            with tempfile.TemporaryDirectory(prefix="shared-fork-") as folder:
                fixture(Path(folder),d,shift)
