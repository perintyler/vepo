"""Disposable Vepo correspondence test. Nothing runs from the fixture."""
from collections import deque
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
    for reverse in (0,1):
        pair=word[::-1] if reverse else word
        cases=(pair,pair+[a],[a]+pair,[pair[0],a,pair[1]],pair+[base],
               pair+[one],[one]+pair,[pair[0],one,pair[1]],
               pair+[one,four],pair+[two,three])
        assert totals(cases[8])==totals(cases[9])=={a:12,earlier:16,base:15}
        for i,w in enumerate(cases):
            assert len(set(w))==len(w)
            raw=(6,base) if i in (0,4) else (7 if i<4 else 8 if i<8 else 12,a)
            assert observe(w)==(pair,raw,(6,base))
            print("BFS",reverse,i,observe(w),totals(w))
            name=f"trial{reverse}{i}"
            answer=v("compose",*w,"--as",name)
            result=read(name)
            print(answer,result)
            conflict=i<5 or i==9
            assert ("1 conflicts" if conflict else "0 conflicts") in answer
            assert ("CONFLICT" in answer)==conflict
            assert result["content"]==("0\n" if conflict else "2\n")
            assert sorted(parents(result["delta_id"]))==sorted(w)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="maximal-key-") as folder:
        fixture(Path(folder),2)
