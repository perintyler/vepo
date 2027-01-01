"""F05 joint correspondence with synthetic post-read status injection."""
from cut_price_control import rank
from itertools import product
from schedule_control import audit
import re

def execute(source,where,build=True):
    lean=Path.home()/"repos/vepo-research/VII - Lean/lean"
    env=dict(os.environ,LEAN_PATH=str(where))
    if build:
        proof=Path(__file__).resolve().parent/"Proofs"
        done={"Std"}
        def compile_unit(name):
            if name in done:
                return
            p=proof/(name+".lean")
            for dep in re.findall(r"^import (\w+)$",p.read_text(),re.M):
                compile_unit(dep)
            subprocess.run([lean,"-R",proof,"-o",where/(name+".olean"),p],
                           env=env,check=True,stdout=subprocess.DEVNULL)
            done.add(name)
        compile_unit("ReplayGlobal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()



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

    attempts=[]
    def cmd(*args, data="", fail=False):
        attempts.append(args)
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
    for u,vv in product(range(2),repeat=2):
        (root/f"pair{u}{vv}.txt").write_text("1"+"0"*u+"0"*vv+"1\n")
    cmd("git", "add", "marker","pair00.txt","pair01.txt","pair10.txt","pair11.txt")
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
    pins={}
    for i,head in enumerate((a,b)):
        for j in range(2):
            word=[head]+[c]*j
            maxima,full,reduced=observe(word)
            if j:
                assert full==((1,a) if not i else (3,base))
                assert reduced==(None if not i else (3,base))
                name="join"+str(i)
                out=v("compose",*word,"--as",name,"--fail-on-conflict")
                print("compose stdout",repr(out))
                result=pin(name,i)
                if i:
                    assert sorted(parents(result))==sorted(word)
                else:
                    assert result==c
            else:
                result=head
                assert full==reduced==None
            pins[i,j]=result
            print("graph oracle",word,"maxima",maxima,"full",full,"reduced",reduced,"result",result)

    pairs=list(product(range(2),repeat=2))
    matrix=[]
    for i,u in pairs:
        row=[]
        for j,w in pairs:
            node=pins[i,j]
            marker=read(node)
            path=f"pair{u}{w}.txt"
            lit=json.loads(v("read",node,path,"--json"))
            assert all(r["delta_id"]==node and not r["executable"] for r in (marker,lit))
            assert marker["path"]=="marker" and lit["path"]==path
            assert lit["content"]=="1"+"0"*(u+w)+"1\n"
            hit=u+w==2
            found=cmd("vepo","grep",node,"00",path,fail=not hit)
            assert found==(path+":1: 1001" if hit else "")
            value=int(marker["content"]=="1\n" and not found)
            row.append(value)
            print("pair",i,u,j,w,node,"marker",repr(marker["content"]),"literal",path,repr(found),value)
        matrix.append(row)
    diagonal=[[r[0],r[3]] for r in matrix]
    assert rank(matrix)==4 and rank(diagonal)==2
    assert len(set(map(tuple,matrix)))==4 and len(set(map(tuple,diagonal)))==2
    ts=list(zip(*matrix))
    assert audit([[t] for t in ts],list(product(range(2),repeat=4)))==(42,8,8)
    assert audit([ts],[(0,),(1,)])==(5,5,5)
    misses=0
    for key,node in pins.items():
        for schedule in pairs:
            results=[]
            before=len(attempts)
            for enabled in schedule:
                got=read(node)
                assert got["delta_id"]==node and got["path"]=="marker"
                assert got["content"]==str(matrix[2*key[0]][2*key[1]])+"\n"
                results.append(("ok",got["content"]) if enabled else ("error","injected refusal"))
            assert attempts[before:]==[("vepo","read",node,"marker","--json")]*2
            print("two native reads",node,"marker","injected schedule",schedule,"wrapper",results)
            misses+=results[0]!=results[1]
    assert misses==8
    assert not v("read",pins[1,1],"absent","--json",fail=True)
    assert len(attempts)<500
    print("all subprocess calls",len(attempts),"duplicate errors",misses,"real absent-path check passed")
    return matrix

def run(where,build=True):
    src="""import ReplayGlobal
open Shared.Replay
#eval do
  for x in all do
    IO.println (all.map fun q => (ok x q).toNat)
  IO.println [(listRows patterns).eraseDups.length,(listRows common).eraseDups.length]
"""
    rows=[json.loads(s) for s in execute(src,where,build)]
    assert rows[-1]==[42,5]
    with tempfile.TemporaryDirectory(prefix="joint-paths-") as folder:
        matrix=fixture(Path(folder))
    assert matrix==rows[:-1]
    print("native observations and Lean verdicts",matrix,"tagged model rows",rows[-1])

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="joint-model-") as folder:
        run(Path(folder))
