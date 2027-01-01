"""Check saturated columns, cyclic countercontrol and spare-ID swap."""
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
        compile_unit("RewireSpare")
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
import RewireSpare
open Envelope.Rewire.Spares
#eval do
  for g in [g0,g1,g2,g3,g4,g5,g6,g7] do
    IO.println (g.map (fun (p : Nat × Nat) => [p.1,p.2]))
"""
    gs=[]
    for line in execute(src,where,build):
        h=[set() for _ in range(5)]
        for i,j in json.loads(line):
            h[i].add(j)
        assert acyclic(h) and distances(h)[0][3]==3 and not h[3]
        gs.append(h)
    assert len(gs)==8
    assert [[i for i in range(5) if s[i]!=t[i]] for s,t in zip(gs,gs[1:])]==[
        [4],[0],[1],[4],[2],[0],[4]]
    cyclic=[row.copy() for row in gs[-1]]
    cyclic[1].add(2)
    assert not acyclic(cyclic) and distances(cyclic)[0][3]==3
    count=0
    for b in (3,4):
        opts=[tuple(j for j in range(b) if mask>>j&1) for mask in range(2**b)]
        seen={}
        # Enumerate the forced Hamiltonian shortest order and all optional
        # loops/back edges. The last vertex can have arbitrary outgoing edges.
        from itertools import permutations
        for mid in permutations(range(1,b-1)):
            p=(0,*mid,b-1)
            index={v:k for k,v in enumerate(p)}
            choices=[[r for r in opts if all(index[x]<=index[v]+1 for x in r)
                      and (v==b-1 or p[index[v]+1] in r)] for v in range(b)]
            for h in product(*choices):
                col=tuple(d[b-1] for d in distances(h).values())
                assert col[0]==b-1
                for i in range(b):
                    key=(i,h[:i],h[i+1:])
                    assert seen.setdefault(key,col)==col
                count+=1
    assert count==2112
    print(count,"saturated graphs, seven DAG moves and cyclic control")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="spare-") as folder:
        run(Path(folder))
