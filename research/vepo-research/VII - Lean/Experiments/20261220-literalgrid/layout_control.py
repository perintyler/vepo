"""Check exact optional block layout and both separator errors by direct string search."""
from pathlib import Path
from itertools import product
import json
import os
import re
import subprocess
import tempfile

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
        compile_unit("ComparatorLayout")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def emit(i):
    return "".join("0"*size for size in (2,1) if i&size)

def layout(x,y,bad=False):
    def fragment(i):
        a=emit(y[i])+("1" if bad else "")+emit(x[i])
        c=emit(x[i+1])+emit(y[i+1])
        return a+"1"+c
    return "1".join(fragment(i) for i in (0,2))

def grep_fixture(root,lines):
    env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
    env.update(GIT_AUTHOR_NAME="Test",GIT_COMMITTER_NAME="Test",
               GIT_AUTHOR_EMAIL="test@example.invalid",GIT_COMMITTER_EMAIL="test@example.invalid",
               GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_DATE="2020-01-01T00:00:00Z",GIT_COMMITTER_DATE="2020-01-01T00:00:00Z")
    def cmd(*args,code=0):
        r=subprocess.run(args,cwd=root,env=env,capture_output=True,text=True,timeout=30)
        assert r.returncode==code,(args,r.returncode,r.stderr,r.stdout[:100])
        return r.stdout.strip()
    cmd("git","init","-q","-b","main")
    src="\n".join(lines)+"\n"
    (root/"grid.txt").write_text(src)
    (root/"safe.txt").write_text("0001000\n")
    cmd("git","add","grid.txt","safe.txt")
    oid=cmd("git","commit-tree",cmd("git","write-tree"),"-m","grid")
    cmd("git","update-ref","refs/heads/main",oid)
    cmd("vepo","init")
    cmd("vepo","new","sample")
    data=json.loads(cmd("vepo","read","sample","grid.txt","--json"))
    rev=data["delta_id"]
    assert data["content"]==src
    found=[line.strip() for line in cmd("vepo","grep",rev,"0000","grid.txt","--max","1000").splitlines()]
    wanted=["grid.txt:"+str(i)+": "+s for i,s in enumerate(lines,1) if "0000" in s]
    assert found==wanted,(found[:2],wanted[:2],len(found),len(wanted))
    assert not cmd("vepo","grep",rev,"0000","safe.txt",code=1)
    print(cmd("vepo","--version"),oid,rev,"native lines",len(found))

def run(where,build=True):
    states=list(product(range(4),repeat=4))
    rows=set()
    hits=0
    for x in states:
        row=[]
        for y in states:
            result="0000" not in layout(x,y)
            assert result==all(a+b<4 for a,b in zip(x,y))
            hits+=not result
            row.append(result)
        rows.add(tuple(row))
    assert len(rows)==256 and hits==55536
    lo=(0,0,0,0)
    hi=(1,0,0,0)
    assert all(("0000" in layout(lo,y,True))==("0000" in layout(hi,y,True)) for y in states)
    assert "0000" in layout(hi,(3,0,0,0))
    intact=layout((0,3,1,0),lo)
    assert "0000" not in intact and "0000" in intact[:4]+intact[5:]
    src="""import ComparatorLayout
open Comparator Comparator.Literal
#eval do
  let xs := states [3,3,3,3]
  for x in xs do
    for y in [x,opposite [3,3,3,3] x,origin [3,3,3,3]] do
      IO.println (String.ofList ((physical 2 2 x y).map fun (z : Bool) => if z then '1' else '0'))
"""
    lines=execute(src,where,build)
    assert lines==[layout(x,y) for x in states for y in (x,tuple(3-a for a in x),lo)]
    with tempfile.TemporaryDirectory(prefix="grid-grep-") as folder:
        grep_fixture(Path(folder),lines)
    print("masks",len(states)**2,"profiles",len(rows),"fails",hits,"Lean strings",len(lines))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="layout-") as folder:
        run(Path(folder))
