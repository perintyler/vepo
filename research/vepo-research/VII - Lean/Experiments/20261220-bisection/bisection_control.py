"""Independent retry schedules, radius and fixed-deletion checks on comparator grids."""
from pathlib import Path
from itertools import product,combinations
import os
import re
import json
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
        compile_unit("SearchRadius")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def response(x,y,levels):
    return all(i+j<m for i,j,m in zip(x,y,levels,strict=True))

def bisect(x,levels,erased):
    out=[]
    qs=[]
    for i,m in enumerate(levels):
        lo,hi=0,m
        while lo+1<hi:
            mid=(lo+hi)//2
            q=tuple(0 if j!=i else m-mid for j in range(len(x)))
            qs.append(q)
            if len(qs)-1 in erased:
                continue
            if response(x,q,levels):
                hi=mid
            else:
                lo=mid
        out.append(lo)
    assert tuple(out)==x
    return qs

def cases(bs,e):
    levels=[1<<b for b in bs]
    states=list(product(*(range(m) for m in levels)))
    axes={q for q in states if sum(i!=0 for i in q)==1}
    assert len(axes)==sum(m-1 for m in levels)
    assert max((sum(i.bit_count() for i in q) for q in axes),default=0)==max(bs,default=0)
    depth=sum(bs)+e if sum(bs) else 0
    worst=count=0
    used=set()
    for x in states:
        for h in range(e+1):
            for drops in combinations(range(depth),h):
                qs=bisect(x,levels,set(drops))
                worst=max(worst,len(qs))
                count+=1
                used.update(qs)
    assert used==axes and worst==depth
    def covers(qs):
        return len({tuple(response(x,y,levels) for y in qs) for x in states})==len(states)
    fixed=sorted(axes)*(e+1)
    assert covers(axes)
    for h in range(e+1):
        for drops in combinations(range(len(fixed)),h):
            kept={y for i,y in enumerate(fixed) if i not in drops}
            assert kept==axes
            count+=1
    for y in axes:
        assert not covers(axes-{y})
    return count

def run(where,build=True):
    total=sum(cases(bs,e) for bs in [[],[0],[0,0],[1],[2,1],[0,3,1],[4,2],[2]*4]
              for e in range(3))
    assert total<1000000
    src="""import SearchRadius
open Comparator Comparator.Search Transcript Envelope.Retry
def code (x : Grid (shape [2,1])) := 2*x.1.val+x.2.1.val
#eval do
  let t := identify [2,1]
  for x in states (shape [2,1]) do
    let f := answer (shape [2,1]) x
    IO.println ([code (readout f t)] ++ (trace f t).map code)
    let u := repeatAsk (origin (shape [2,1])) 5 t
    let v := burn 2 u
    IO.println ([code (readout f v)] ++ (trace f v).map code)
"""
    lines=execute(src,where,build)
    expected=[]
    for x in product(range(4),range(2)):
        expected.extend([[2*a+b for a,b in [x]+bisect(x,[4,2],set())]]*2)
    assert list(map(json.loads,lines))==expected
    print("states and erasure patterns or fixed deletions",total,"Lean traces",len(lines))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="bisection-") as folder:
        run(Path(folder))
