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
        compile_unit("SpreadOptimum")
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

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="spread-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import SpreadOptimum
open Occupancy.Spread
#eval do
  for n in List.range 5 do
    for t in List.range 6 do
      for r in List.range (min (block n) 20) do
        let m := t*block n+r
        IO.println [n+4,m,width n m,twos r]
"""
    seen={}
    for k,m,w,p in map(json.loads,execute(src,where,build)):
        B=2**(k-2)
        t,r=divmod(m,k*B)
        assert 2*p<=r
        def gap(c,q):
            v=2*m-(c*k*B//2+q)
            return (v+c*B+2)//3-(v+2)//3
        best=max(gap(c,q) for c in range(t+1)
                  for q in range(min(3,(m-c*k*B)//2+1)))
        assert gap(t,p)==w==best
        seen[k,m]=w
    count=0
    for m in range(37):
        groups={}
        for p in partitions(m,4):
            idx=tuple(sum(m**b-(m-i)**b for i in p) for b in (1,2,3))
            d=m-max(p,default=0)
            odd=sum(i%2 for i in p)
            price=min(max(2,d) if d else 0,(3*m+odd+5)//6)
            groups.setdefault(idx,[]).append(price)
            count+=1
        g=max(max(v)-min(v) for v in groups.values())
        assert g==seen[4,m]
    assert len(seen)+count<10000
    print(len(seen),"width comparisons",count,"profiles", [seen[4,m] for m in (16,17,18)])
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
