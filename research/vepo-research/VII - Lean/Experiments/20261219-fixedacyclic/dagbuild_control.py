"""Compare the fixed-ID DAG solver to direct enumeration and check its witnesses."""
from pathlib import Path
from itertools import product,combinations_with_replacement,combinations
import os
import re
import json
import tempfile
import subprocess
from history_control import extracted
from pool_control import child,rows
from double_control import observe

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
        compile_unit("FixedBlocked")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from history_control import best

from rewire_control import distances

def acyclic(g):
    reach=distances(g)
    return all(i not in reach[j] for i,row in enumerate(g) for j in row)

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="spare-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import FixedBlocked
open Envelope Envelope.Rewire.Geometry.Fixed
def asTable (rows : List Word) : Winners.Table := fun i j =>
  let d := ((rows[i]?).getD [])[j]?.getD 99
  if d=99 then none else some d
def report (ids : Word) (B : Nat) (rows : List Word) : IO Unit := do
  let T := asTable rows
  IO.println (if accepts ids B T then 1 else 0)
  IO.println ((List.range B).map (build ids B T))
  IO.println ((List.range B).filter (fun x => !(ready ids B T B x)))
#eval do
  report [] 0 []
  for r in [1,2,99] do
    for s in [1,2,99] do
      for x in [1,2,99] do
        for y in [1,2,99] do
          report [0,1] 3 [[0,r,x],[s,0,y]]
"""
    lines=iter(execute(src,where,build))
    def read():
        return json.loads(next(lines))
    assert [read(),read(),read()]==[1,[],[]]
    dags=set()
    for bits in range(512):
        g=[[j for j in range(3) if bits>>(3*i+j)&1] for i in range(3)]
        if acyclic(g):
            t=distances(g)
            dags.add(tuple(tuple(t[x].get(j,99) for j in range(3)) for x in range(2)))
    checked=forced=0
    for r,s,x,y in product((1,2,99),repeat=4):
        D=((0,r,x),(s,0,y))
        ok,g,blocked=read(),read(),set(read())
        assert ok==(D in dags)
        if ok:
            assert acyclic(g) and not blocked
            t=distances(g)
            assert D==tuple(tuple(t[i].get(j,99) for j in range(3)) for i in range(2))
            checked+=1
        elif x<=r+y and y<=s+x:
            assert blocked
            for v in blocked:
                assert any(0<D[i][v]<99 and all(u in blocked for u in range(3)
                    if D[i][u]+1==D[i][v] and all(D[j][v]<=D[j][u]+1 for j in range(2)))
                    for i in range(2))
            forced+=1
    assert not list(lines)
    print("512 graphs, 82 tests including empty, verified DAGs",checked,"blocked",forced)
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="dagbuild-") as folder:
        run(Path(folder))
