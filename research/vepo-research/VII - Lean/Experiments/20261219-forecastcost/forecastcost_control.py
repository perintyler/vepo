"""Solve grouped one-erasure tasks by independent multiset enumeration."""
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
        compile_unit("PriceThree")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from math import comb

def partitions(m,b):
    if m==0:
        yield ()
    for t in range(1,min(m,b)+1):
        for p in partitions(m-t,t):
            yield (t,)+p

def conflict(k,m):
    if k<=1:
        return False
    if k==2:
        return m==2 or m>=4
    if k==3:
        return m>=8
    return m>=k*2**(k-2)

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="forecast-history-") as folder:
        root,a,c=extracted(Path(folder))
    queries=[(k,m,p) for k in range(1,7) for m in range(19) for p in partitions(m,k)]
    for k in range(5,7):
        for d in range(3):
            for s in range(2):
                p=tuple(i for i in range(1,k+1) for _ in range(comb(k,i)) if i%2==s)+(1,)*d
                queries.append((k,sum(p),p))
    results=[]
    for j in range(0,len(queries),100):
        xs=[[k,*p] for k,m,p in queries[j:j+100]]
        src="""
import PriceThree
open Occupancy Envelope.Histogram
#eval do
  for (v : List Nat) in (CASES : List (List Nat)) do
    let k := v.headD 0
    let p : List Nat := v.drop 1
    let xs : List Nat := (p.zipIdx).flatMap (fun (z : Nat × Nat) => List.replicate z.1 z.2)
    let h : Row := fun i => p.count i
    let f := (List.range (k+1)).map (forecast k xs.length h)
    IO.println ((cost xs : Int)::Price.credit k h::f)
""".replace("CASES",json.dumps(xs))
        results.extend(map(json.loads,execute(src,where,build and j==0)))
    assert len(results)==len(queries)<10000
    groups={}
    for (k,m,p),(q,r,*v) in zip(queries,results,strict=True):
        assert v==[sum(m**b-(m-i)**b for i in p) for b in range(k+1)]
        assert r==sum(i//2 for i in p)
        u=m-max(p,default=0)
        assert q==min(max(2,u) if u else 0,r+(2*(m-2*r)+2)//3)
        subset=groups.setdefault((k,m),{}).setdefault(tuple(v[:-1]),{})
        assert subset.setdefault(v[-1],q)==q
    for (k,m),subsets in groups.items():
        assert conflict(k,m)==any(len(set(d.values()))>1 for d in subsets.values()),(k,m)
        if k>=4:
            assert all(len(d)==len(set(d.values())) for d in subsets.values())
    print(len(queries),"profiles",len(groups),"population sizes and bounds")
    print("ambiguous",[s for s in groups if conflict(*s)])
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
