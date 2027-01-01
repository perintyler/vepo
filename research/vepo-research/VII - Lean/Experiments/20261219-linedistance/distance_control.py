"""Compare distance and nearest volume with exhaustive realizations."""
from pathlib import Path
import json
import os
import re
import tempfile
import subprocess
from itertools import product
from alignment_control import search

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
        compile_unit("CopyOptimal")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def graphs():
    return [[],[(0,1,0)],[(0,1,0),(1,2,0)],[(0,1,1),(1,2,1)],
            [(0,1,0),(1,2,0),(2,0,0)],[(0,1,-2),(1,2,0),(2,0,1)],
            [(0,1,0),(1,2,-2),(2,3,0),(3,0,-3)],[(0,1,-1),(0,1,0)]]

def run(where,build=True):
    _,_,forms=search()
    choices={w:[(x//2,y//2) for x,y,z in forms if x+y-z==2*w] for w in range(-3,2)}
    assert (0,3) not in choices[1] and (-1,0) in choices[1]
    assert (0,1) in choices[1] and (1,0) in choices[1]
    print("redistribution on path",[(0,3),(-1,0)],"to",[(0,1),(1,0)])
    cases=0
    compared=0
    tested=0
    success=0
    for edges in graphs():
        n=max((max(i,j)+1 for i,j,_ in edges),default=1)
        actual=set()
        for k,c in enumerate(product(*(choices[w] for i,j,w in edges))):
            assert k<100000
            v=[0]*n
            for (i,j,_),(x,y) in zip(edges,c):
                v[i]+=x
                v[j]+=y
            actual.add(tuple(v))
        low=[0]*n
        high=[0]*n
        arcs=[]
        for i,j,w in edges:
            for v in (i,j):
                low[v]+=max(-2,w-2)
                high[v]+=min(2,w+2)
            if w==0:arcs.extend([(i,n+j),(j,n+i)])
        masks=[]
        for u in product(range(2),repeat=2*n):
            d=sum(u[i]*u[j] for i,j in arcs)
            masks.append((u,d))
        def costs(v):
            cap=[x-l for x,l in zip(v,low)]+[h-x for x,h in zip(v,high)]
            return {u:sum(x*b for x,b in zip(cap,u))-d for u,d in masks}
        requests=list(product(*(range(l,h+1) for l,h in zip(low,high))))
        requests.extend([tuple(x-1 for x in low),tuple(x+1 for x in high)])

        compared+=len(requests)*len(actual)
        assert compared<=6000000
        for v in requests:
            opt=min(sum(abs(a-b) for a,b in zip(v,z)) for z in actual)
            assert opt==-min(costs(v).values())
        requests=([v for v in requests if v not in actual][:16]+sorted(actual)[:4])[:100-tested]
        tested+=len(requests)
        src="""import CopyOptimal
open CutModel.Allocation
def lots : List Lot := LOTS
def test (v : List Int) :=
  let b := fun (i : Nat) => v[i]?.getD 0
  let target := CutModel.Transport.correct (List.range WIDTH) lots b
  (List.range WIDTH).map target
#eval do
  for v in (REQUESTS : List (List Int)) do
    IO.println (test v)
""".replace("LOTS","["+ ",".join(f"⟨{i},{j},1,{w}⟩" for i,j,w in edges)+"]").replace(
            "WIDTH",str(n)).replace("REQUESTS",str([list(v) for v in requests]))
        responses=execute(src,where,build)
        build=False
        for s,v in zip(responses,requests,strict=True):
            w=tuple(json.loads(s))
            assert w in actual
            assert sum(abs(a-b) for a,b in zip(v,w))==-min(costs(v).values())
        print(edges,len(requests),len(actual))
        cases+=len(requests)
        success+=len(actual)
    assert tested==100
    print(compared,"volume comparisons",tested,"repair checks")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="lf-distance-") as folder:
        run(Path(folder))
