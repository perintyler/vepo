"""Test single-edge schedules with independent distances, loops and DAGs."""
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
        compile_unit("RewireSerialize")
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
import RewireSerialize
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
        gs.append(h)
    def score(g):
        return best(distances(g),[0,3])
    assert score(gs[0])==score(gs[-1])==(3,3)
    assert score([s|t for s,t in zip(gs[0],gs[-1])])==(2,3)
    assert score([s&t for s,t in zip(gs[1],gs[2])]) is None
    assert score([s|t for s,t in zip(gs[1],gs[2])])==(3,3)
    checks=valid=dags=0
    for b in range(4):
        opts=[frozenset(j for j in range(b) if mask>>j&1) for mask in range(2**b)]
        words=[w for n in range(2,7) for w in combinations_with_replacement(range(min(2,b)),n)]
        gs=list(product(opts,repeat=b))
        tables={g:distances(g) for g in gs}
        answers={g:[best(tables[g],w) for w in words] for g in gs}
        dag={g:acyclic(g) for g in gs}
        for i in range(b):
            for rest in product(opts,repeat=b-1):
                def graph(s):
                    return rest[:i]+(s,)+rest[i:]
                for s,t in combinations(opts,2):
                    left,right,top=map(graph,(s,t,s|t))
                    for j in range(b):
                        def col(g):
                            return [tables[g][x].get(j) for x in range(b)]
                        assert col(top) in (col(left),col(right))
                    checks+=1
                    if dag[left] and dag[right]:
                        assert dag[top]
                        dags+=1
                    if answers[left]!=answers[right]:
                        continue
                    valid+=1
                    for v in (s,t):
                        for j in sorted((s|t)-v):
                            v=v|{j}
                            assert answers[graph(v)]==answers[left]
                            assert not dag[top] or dag[graph(v)]
    assert checks<10000 and valid and dags
    print(checks,"row pairs",valid,"equal finite probes",dags,"DAG pairs, both negative controls")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="toggle-") as folder:
        run(Path(folder))
