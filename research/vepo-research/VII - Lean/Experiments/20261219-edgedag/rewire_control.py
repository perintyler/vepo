"""Check outgoing rewires with independent shortest paths, including cycles."""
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
        compile_unit("RewireBlock")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from history_control import best

def distances(edges):
    def shortest(x):
        reached={x:0}
        queue=[x]
        for v in queue:
            for z in edges[v]:
                if z not in reached:
                    reached[z]=reached[v]+1
                    queue.append(z)
        return reached
    return {i:shortest(i) for i in range(len(edges))}

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="rewire-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import RewireBlock
open Envelope.Rewire.Example
#eval do
  for u in [false,true] do
    for x in List.range 18 do
      IO.println (parents u x)
    for x in [3,4] do
      IO.println ((paths u 5 x).map (fun (p : Nat × Nat) => [p.1,p.2]))
"""
    lines=iter(execute(src,where,build))
    dags=[]
    for u in (0,1):
        edges=[json.loads(next(lines)) for i in range(18)]
        dags.append(edges)
        g=distances(edges)
        for i in (3,4):
            assert dict(json.loads(next(lines)))==g[i]
        assert best(g,[3,4])==(6,0)
        assert [g[3][0],g[4][0]]==[3-u,3+u]
        assert g[3].keys()&g[4].keys()=={0,1,2}
    assert not list(lines) and [i for i,(a1,b1) in enumerate(zip(*dags)) if a1!=b1]==[3,4]
    x,y=map(distances,dags)
    words=0
    for n in range(2,11):
        for w in product([3,4],repeat=n):
            assert best(x,w)==best(y,w) and observe(x,w)==observe(y,w)
            words+=1
    for i in (3,4):
        z=dags[0].copy()
        z[i]=dags[1][i]
        result=best(distances(z),[3,4])
        assert result==((5,0) if i==3 else (6,1))
    adj=[tuple(i for i in range(3) if mask>>i&1) for mask in range(8)]
    tables={g:distances(g) for g in product(adj,repeat=3)}
    checks=0
    for i in range(3):
        for rows2 in product(adj,repeat=2):
            for p,q in combinations(adj,2):
                s,t=(tables[rows2[:i]+(v,)+rows2[i:]] for v in (p,q))
                for j in range(3):
                    pairs=[(s[u].get(j,99),t[u].get(j,99)) for u in range(3)]
                    assert all(l<=r for l,r in pairs) or all(l>=r for l,r in pairs)
                checks+=1
    assert checks+words<10000
    print(checks,"single-vertex rewrites",words,"DAG words, both isolated changes distinguished")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="rewire-") as folder:
        run(Path(folder))
