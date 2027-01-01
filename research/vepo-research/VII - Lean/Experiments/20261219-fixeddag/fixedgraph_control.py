"""Verify allowed edges and shortest paths inside fixed distance classes."""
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
        compile_unit("FixedShortest")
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
import FixedShortest
open Envelope Envelope.Rewire.Geometry.Fixed
def asTable (rows : List Word) : Winners.Table := fun i j =>
  let d := ((rows[i]?).getD [])[j]?.getD 99
  if d=99 then none else some d
def report (ids : Word) (B : Nat) (rows : List Word) : IO Unit := do
  let T := asTable rows
  IO.println (if check ids B T then 1 else 0)
  IO.println ((List.range B).map fun x => (List.range B).filter (can ids B T x))
#eval do
  report [0,1] 4 [[0,99,1,2],[99,0,1,99]]
  for r in [1,2,99] do
    for s in [1,2,99] do
      for x in [1,2,99] do
        for y in [1,2,99] do
          report [0,1] 3 [[0,r,x],[s,0,y]]
"""
    lines=iter(execute(src,where,build))
    def read():
        return json.loads(next(lines))
    assert read()==0
    assert 3 not in read()[2]
    def rows(g):
        return [{j for x,j in g if x==i} for i in range(3)]
    def key(g,ids):
        t=distances(rows(g))
        return tuple(tuple(t[x].get(j,99) for j in range(3)) for x in ids)
    def graphs(edges):
        return [frozenset(e for i,e in enumerate(edges) if mask>>i&1)
                for mask in range(2**len(edges))]
    allgraphs=graphs(list(product(range(3),repeat=2)))
    classes={}
    for g in allgraphs:
        classes.setdefault(key(g,[0,1]),[]).append(g)
    for r,s,x,y in product((1,2,99),repeat=4):
        matches=classes.get(((0,r,x),(s,0,y)),[])
        assert read()==bool(matches)
        permitted=frozenset((i,j) for i,w in enumerate(read()) for j in w)
        if matches:
            assert permitted in matches and permitted==frozenset.union(*matches)
    assert not list(lines)
    loops=[g for g in allgraphs if all(i!=j for i,j in g)]
    count=dagpairs=badunion=0
    for ids in ([],[0],[0,1]):
        for dag in (False,True):
            families={}
            for g in loops:
                if dag and not acyclic(rows(g)):
                    continue
                families.setdefault(key(g,ids),set()).add(g)
            for group in families.values():
                for g in group:
                    todo=[g]
                    steps={g:0}
                    for h in todo:
                        for i,j in product(range(3),repeat=2):
                            f=h^{(i,j)}
                            if f in group and f not in steps:
                                todo.append(f)
                                steps[f]=steps[h]+1
                    for t in group:
                        if sorted(g)>=sorted(t):
                            continue
                        assert steps[t]==len(g^t)
                        depth=distances(rows(t))
                        order=sorted(range(3),key=lambda j:sum(j in depth[i] for i in range(3)))
                        h=g
                        for j in order:
                            for e in sorted(t-g)+sorted(g-t):
                                if e[1]==j:
                                    h=h^{e}
                                    assert h in group
                        assert h==t
                        count+=1
                        dagpairs+=dag
                        badunion+=dag and not acyclic(rows(g|t))
    assert count+512+82<10000 and badunion
    print("512 graphs",len(classes),"realized tables, 82 tests",count,"pairs",dagpairs,
          "DAG pairs",badunion,"cyclic unions")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixedgraph-") as folder:
        run(Path(folder))
