"""Replay graph programs on zero, cyclic, duplicate-ID, triangle, swap and obstruction inputs."""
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
        compile_unit("RewireProgram")
        compile_unit("RewireSpare")
        compile_unit("RewireTriangle")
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
    src="""
import RewireProgram
import RewireTriangle
import RewireSpare
import RewireBlock
open Envelope Envelope.Rewire Envelope.Rewire.Planner
def matrix (v : Nat) (i : Nat) : Word :=
  if i<2 then (List.range 2).filter fun j => v.testBit (i*2+j) else []
def parentsOf (es : Spares.Arcs) (i : Nat) : Word :=
  (es.filter fun p => p.1 == i).map Prod.snd
def runCase (ids : Word) (b : Nat) (f g : Nat → Word) : IO Unit := do
  let idsB := List.range b
  IO.println (idsB.map f)
  IO.println (idsB.map g)
  IO.println (idsB.map (fun i => idsB.map (fun j => (table b f i j).getD (b+1))))
  IO.println (idsB.map (fun i => idsB.map (fun j => (table b g i j).getD (b+1))))
  match produce ids b f g with
  | none => IO.println "no"
  | some prog =>
    IO.println "yes"
    for t in List.range (2*(b*b)+1) do
      IO.println ((List.range (b*b)).map (prog t))
#eval do
  runCase [] 0 (matrix 0) (matrix 0)
  runCase [0,1] 3 Triangle.left Triangle.right
  runCase [0,3] 4 (parentsOf Spares.g0) (parentsOf Spares.g7)
  runCase [0,0,1] 2 (matrix 6) (matrix 15)
  runCase [3,4] 18 (Example.parents false) (Example.parents true)
  for i in List.range 16 do
    for j in List.range 16 do
      runCase [0,1] 2 (matrix i) (matrix j)
"""
    lines=iter(execute(src,where,build))
    def read():
        return json.loads(next(lines))
    ok=states=0
    for visible in [[],[0,1],[0,3],[0,0,1],[3,4]]+[[0,1]]*256:
        left,right=read(),read()
        b=len(left)
        assert len(right)==b
        for rows,actual in [(left,read()),(right,read())]:
            t=distances(rows)
            assert actual==[[t[x].get(j,b+1) for j in range(b)] for x in range(b)]
        words=[w for n in range(2,7) for w in combinations_with_replacement(sorted(set(visible)),n)]
        def evaluate(graph):
            t=distances(graph)
            scores=[best(t,w) for w in words]
            marks={(i,r[1],t[i][r[1]]) for w,r in zip(words,scores) if r for i in w}
            return scores,marks
        a1,m=evaluate(left)
        a2,n=evaluate(right)
        flag=next(lines)
        if b==18:
            assert a1==a2 and m!=n
        assert flag==("yes" if m==n else "no")
        if flag=="no":
            continue
        ok+=1
        assert a1==a2
        dag=acyclic(left) and acyclic(right)
        pad=lambda g:list(map(set,g))+[set() for _ in range(b*b-b)]
        prev=pad(left)
        for s in range(2*b*b+1):
            g=list(map(set,read()))
            assert len(g)==b*b and all(0<=j<b*b for row in g for j in row)
            assert sum(p!=q for p,q in zip(prev,g))<=1
            assert s or prev==g
            assert not dag or acyclic(g)
            assert evaluate(g)==(a1,m)
            prev=g
            states+=1
        assert prev==pad(right)
    assert not list(lines) and states<10000
    print("261 endpoint pairs",ok,"successful",states,"generated states verified, including empty")
    t={a:{a:0,root:1},c:{c:0,a:1,root:2}}
    assert observe(t,[a,c])==([c],a,None)
    print("native parent and maximal absence passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="graphtrace-") as folder:
        run(Path(folder))
