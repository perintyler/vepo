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
        compile_unit("HistogramOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from functools import cache

@cache
def match(xs):
    if not xs:
        return 0
    tail=xs[1:]
    return max([match(tail)]+[1+match(tail[:j]+tail[j+1:]) for j,y in enumerate(tail) if y==xs[0]])

def partitions(n):
    if not n:
        yield ()
    else:
        for p in partitions(n-1):
            for i in range(max(p,default=-1)+2):
                yield p+(i,)

def independent(xs):
    p=match(xs)
    costs=[]
    for y in set(xs)|{-1}:
        diff=sum(x!=y for x in xs)
        costs.append(0 if not diff else max(diff,2))
    return p,min(min(costs),p+(2*(len(xs)-2*p)+2)//3)

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="histogram-history-") as folder:
        root,a,c=extracted(Path(folder))
    patterns=[p for m in range(8) for p in partitions(m)]
    patterns.extend([(0,0,0,1,1,1,2,3,4),(0,0,0,1,1,2,2,3,4)])
    results=[]
    for k in range(0,len(patterns),150):
        part=patterns[k:k+150]
        src="""
import HistogramOptimum
open Envelope.Histogram
#eval do
  for xs in (PATTERNS : List (List Nat)) do
    IO.println [pairs xs (unique xs), cost xs]
""".replace("PATTERNS",json.dumps(part))
        results.extend(map(json.loads,execute(src,where,build and k==0)))
    assert len(patterns)==len(results)<10000
    for xs,r in zip(patterns,results,strict=True):
        assert tuple(r)==independent(xs),(xs,r)
    assert results[-2:]==[[2,6],[3,5]]
    print(len(results),"histograms, nine-label witnesses",results[-2:])
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    replies=[observe(t,[a,c]),None,observe(t,[a,c])]
    assert replies[0]==replies[2]==([c],a,None) and replies[1] is None
    print("external failure distinct from absent maximal answer passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixed-check-") as folder:
        run(Path(folder))
