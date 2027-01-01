"""Compare the metric width solver to independent finite column searches."""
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
        compile_unit("MetricSolve")
        compile_unit("MetricTie")
        compile_unit("MetricGapGraph")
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
import MetricSolve
import MetricTie
import MetricGapGraph
open Envelope Envelope.Rewire.Geometry.Width
def showCost (ids : Word) (B : Nat) (T U : Winners.Table) : IO Unit := do
  IO.println ids
  IO.println B
  for A in [T,U] do
    IO.println (ids.map fun x => (List.range B).map fun j => (A x j).getD 99)
  IO.println ((solve Guarded.localQuery ids B T U).getD 99)
def tieRow (u : Bool) : Winners.Table := fun x j =>
  if x=j then some 0 else Atomic.star u x j
#eval do
  showCost [] 0 Tie.baseline Tie.extra
  showCost [0,1,0] 3 (Gap.costs 2 true) (Gap.costs 2 false)
  showCost [2,3] 4 Tie.baseline Tie.extra
  showCost [2,3] 4 Tie.baseline (Capping.cap 1 Tie.extra)
  showCost [0] 1 (fun _ _ => none) (fun _ _ => none)
  showCost [3,4] 5 (tieRow false) (tieRow true)
  for x in [1,2,3,4] do
    for y in [1,2,3,4] do
      let U := fun i j => if j=2 then some (if i=0 then x else y) else Gap.costs 2 true i j
      showCost [0,1] 3 (Gap.costs 2 true) U
"""
    lines=iter(execute(src,where,build))
    inf=99
    count=probes=0
    outcomes=[]
    def read():
        return json.loads(next(lines))
    def data(ids):
        return {i:{j:d for j,d in enumerate(row) if d!=inf} for i,row in zip(ids,read())}
    for _ in range(22):
        ids=read()
        b=read()
        t,u=data(ids),data(ids)
        result=read()
        ids=sorted(set(ids))
        def metric(v):
            return all(v[i].get(i)==0 and all((v[i].get(j)!=0 or i==j) for j in range(b))
                       and all(v[i].get(j,inf)<=v[i].get(k,inf)+v[k].get(j,inf)
                               for j in range(b) for k in ids) for i in ids)
        words=[w for n in range(2,10) for w in combinations_with_replacement(ids,n)]
        def answer(v):
            return tuple(best(v,w) for w in words)
        scores=answer(t)
        if not metric(t) or not metric(u) or scores!=answer(u):
            assert result==inf
            outcomes.append(result)
            continue
        top=max([0]+[d for v in (t,u) for i in ids for d in v[i].values()])
        widths=[0]
        for j in range(b):
            start=tuple(t[i].get(j,inf) for i in ids)
            goal=tuple(u[i].get(j,inf) for i in ids)
            allowed=[]
            for ds in product([inf,*range(top+2)],repeat=len(ids)):
                v={i:dict(t[i]) for i in ids}
                for i,d in zip(ids,ds):
                    if d==inf:
                        v[i].pop(j,None)
                    else:
                        v[i][j]=d
                probes+=1
                if metric(v) and answer(v)==scores:
                    allowed.append(ds)
            assert start in allowed and goal in allowed
            for width in range(len(ids)+1):
                queue=[start]
                seen={start}
                for p in queue:
                    for q in allowed:
                        if q not in seen and sum(a!=b for a,b in zip(p,q))<=width:
                            queue.append(q)
                            seen.add(q)
                if goal in seen:
                    widths.append(width)
                    break
        assert result==max(widths)
        outcomes.append(result)
    assert probes<10000 and not list(lines)
    assert outcomes[:6]==[0,2,1,inf,inf,2]
    print("22 solver results",outcomes,"column profiles",probes)
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="metricsearch-") as folder:
        run(Path(folder))
