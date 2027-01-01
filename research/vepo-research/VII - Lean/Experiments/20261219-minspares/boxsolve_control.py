"""Check the certified reachability solver against direct graph search."""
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
        compile_unit("BoxSwap")
        compile_unit("RewireBlock")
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
    def graph(e):
        return [[j for x,j in e if i==x] for i in range(3)]
    edges=list(product(range(3),repeat=2))
    graphs=[frozenset(e for i,e in enumerate(edges) if n>>i&1) for n in range(512)]
    table={g:distances(graph(g)) for g in graphs}
    def key(g,l):
        return tuple(tuple(table[g][i].get(j,99) for j in range(3)) for i in range(l))
    tables={l:sorted({key(g,l) for g in graphs}) for l in (1,2)}
    dags={g for g in graphs if acyclic(graph(g))}
    src="""
import BoxSwap
import RewireBlock
open Envelope Envelope.Rewire Envelope.Rewire.Geometry.Fixed.Jump
def asTable (rows : List Word) : Winners.Table := fun i j =>
  let d := ((rows[i]?).getD [])[j]?.getD 99
  if d=99 then none else some d
def bit (x : Bool) := if x then 1 else 0
def allPairs (ids : Word) (ts : List (List Word)) : IO Unit := do
  for a in ts do
    for b in ts do
      IO.println ([false,true].map fun d => bit (solve ids 3 d (asTable a) (asTable b)))
def report (ids : Word) (B : Nat) (d : Bool) (f g : Nat → Word) : IO Unit := do
  IO.println ((minimum ids B d f g).getD 99)
#eval do
  report [] 0 true (fun _ => []) (fun _ => [])
  report [0,0] 3 false (fun x => if x=0 then [1,1] else []) (fun _ => [])
  report [0,1] 2 true (fun x => if x=0 then [1] else []) (fun _ => [])
  report [3,4] 18 true (Example.parents false) (Example.parents true)
  IO.println (bit (solve [0] 1 false (asTable [[99]]) (asTable [[99]])))
  for d in [false,true] do
    IO.println (bit (test [0,3] 4 d (parents Spares.g0) (parents Spares.g7)))
  allPairs [0] CASEONE
  allPairs [0,1] CASETWO
""".replace('CASEONE',json.dumps(tables[1])).replace('CASETWO',json.dumps(tables[2]))
    lines=iter(execute(src,where,build))
    def read():
        return json.loads(next(lines))
    assert [read() for i in range(7)]==[0,0,99,99,0,0,0]
    print("empty, duplicate, visible mismatch, changed marks, invalid diagonal and two swap controls")
    def reach(adj,g):
        stack=[g]
        found={g}
        for x in stack:
            for y in adj[x]-found:
                found.add(y)
                stack.append(y)
        return found
    pairs=0
    for l in (1,2):
        outputs={g:tuple(best(t,w) for n in range(2,8)
                    for w in combinations_with_replacement(range(l),n)) for g,t in table.items()}
        answers={(t,u):read() for t in tables[l] for u in tables[l]}
        for dag,world in enumerate((set(graphs),dags)):
            direct={g:set() for g in world}
            for g in world:
                for e in set(edges)-g:
                    h=g|{e}
                    if h in world and outputs[g]==outputs[h]:
                        direct[g].add(h)
                        direct[h].add(g)
            remaining=world.copy()
            good=set()
            while remaining:
                group=reach(direct,next(iter(remaining)))
                remaining-=group
                keys={key(g,l) for g in group}
                good.update(product(keys,repeat=2))
            assert good=={p for p,v in answers.items() if v[dag]}
            print(l,"sources DAG",dag,"successful ordered pairs",len(good))
            pairs+=len(answers)
    assert pairs<10000 and not list(lines)
    print(pairs,"solver comparisons passed")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="boxsolve-") as folder:
        run(Path(folder))
