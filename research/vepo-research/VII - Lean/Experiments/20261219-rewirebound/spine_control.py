"""Compare canonical spines and bounded row sweeps on small finite graphs."""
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
        compile_unit("RewireBound")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from history_control import best

from rewire_control import distances

def acyclic(g):
    reach=distances(g)
    return all(i not in reach[j] for i,row in enumerate(g) for j in row)

def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="spine-history-") as folder:
        root,a,c=extracted(Path(folder))
    src="""
import RewireBound
open Envelope.Rewire
#eval do
  for b in List.range 5 do
    IO.println (pool b (b-1))
    for i in List.range b do
      IO.println ((List.range b).map (slot b i))
"""
    lines=iter(execute(src,where,build))
    total=0
    dag_count=0
    for b in range(5):
        cut=int(next(lines))
        assert cut==b*b
        ids=[json.loads(next(lines)) for _ in range(b)]
        assert sorted(sum(ids,[]))==list(range(cut))
        if b>3:
            continue
        vis=range(min(2,b))
        words=[w for n in range(2,7) for w in combinations_with_replacement(vis,n)]
        def answers(g):
            t=distances(g)
            return [best(t,w) for w in words]
        adj=[{j for j in range(b) if mask>>j&1} for mask in range(2**b)]
        for rows1 in product(adj,repeat=b):
            g=list(rows1)+[set() for _ in range(cut-b)]
            table=distances(g)
            want=answers(g)
            dag=acyclic(g)
            dag_count+=dag
            spine=[set() for _ in range(cut)]
            for i in vis:
                for x,y in zip(ids[i],ids[i][1:]):
                    spine[x].add(y)
            for w,result in zip(words,want):
                if result is None:
                    continue
                _,j=result
                for i in set(w):
                    d=table[i][j]
                    if d:
                        spine[ids[i][d-1]].add(j)
            h=g.copy()
            for i in range(cut):
                if i<cut-b:
                    h[i]=h[i]|spine[i]
                else:
                    j=i-(cut-b)
                    h[j]=spine[j]
                assert answers(h)==want
                assert not dag or acyclic(h)
            assert h==spine
            total+=1
    assert not list(lines) and total==531
    print(total,"schedules",dag_count,"acyclic, cuts including zero and one")
    # An exit one level too early changes the winning sum.
    assert best(distances([{2},set(),{1}]),[0,1])==(2,1)
    assert best(distances([{1},set(),{1}]),[0,1])==(1,1)
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("shortcut detected, native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="spine-") as folder:
        run(Path(folder))
