"""Depth-two DAG family verified against BFS, cached seeds and signed reports."""
from pathlib import Path
import os
import json
import re
import subprocess
import tempfile
import history_control as hist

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
        compile_unit("BinaryOptimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="graph-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    src="""
import BinaryOptimum
open Envelope Envelope.Winners Envelope.Pricing Envelope.QueryDAG
def compareAll (t : Table) (ts : Word) : Oracle := fun w =>
  let ks := ts.filter (fun j => w.all (fun x => (t x j).isSome))
  ks.foldl (fun p j => if total t w j < p.2 then (j,total t w j) else p) (99,1000000)
def table (m a : Nat) : Table := fun x c =>
  let y := source m x
  let j := c - 3*N m
  if c=x then some 0
  else if c=hub m x then some 1
  else if c=sink m j && (j=Scalar.A m || j=Scalar.B m ||
    (0<j && j≤m && (y=0 || y=j))) then some (BinaryQuery.fee m a y j)
  else none
#eval do
  for m in List.range' 1 5 do
    let xs := BinaryQuery.book m
    for e in xs do
      IO.println (e.label::e.score::e.input)
    for a in List.range (m+1) do
      let oracle := compareAll (table m a) (List.range (4*N m))
      IO.println (queries xs (pairSet m) [0] []).length
      IO.println ((report oracle xs (pairSet m) [0] []).map Prod.fst)
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+f"""
#eval do
  let t := native 1
  let xs := bank Guarded.localQuery t [{a},{c}] [0,1,2]
  IO.println ((queries xs [{c}] [{c}] []).length)
  IO.println ((report (compareAll t [0,1,2]) xs [{c}] [{c}] []).map Prod.fst)
  IO.println (BinaryQuery.free xs [{c}] [{c}] [])
"""
    from itertools import product
    from collections import deque
    lines=iter(execute(src,where,build))
    tests=0
    for m in range(1,6):
        N=m+3
        seeds=[json.loads(next(lines)) for _ in range(2*m+5)]
        models=[]
        for alt in range(m+1):
            arcs=[[] for _ in range(4*N)]
            for x in range(N):
                y=0 if x==m+2 else x
                arcs[x].append(x+N)
                for i in range(1,m+3):
                    if i<=m and y not in (0,i):
                        continue
                    level=int(y==0) if i in (m+2,alt) else int(y!=0)
                    arcs[x+N*level].append(3*N+i)
            t={}
            for x in range(N):
                t[x]={x:0}
                todo=deque([x])
                while todo:
                    v=todo.popleft()
                    for j in arcs[v]:
                        assert v<j<4*N
                        if j not in t[x]:
                            t[x][j]=t[x][v]+1
                            todo.append(j)
                assert max(t[x].values())<=2
            models.append(t)
            for j,n,*w in seeds:
                assert hist.best(t,w)==(n,j)
            retained=[j for j,n,*w in seeds if 0 in w and m+2 in w]
            assert len(retained)==m+2==int(next(lines))
            assert sorted(json.loads(next(lines)))==sorted(j for j in retained if t[0][j]==1)
        for i in range(1,m+1):
            assert hist.best(models[i],[i,i])==hist.best(models[0],[i,i])==(0,i)
            assert hist.best(models[0],[0,m+2,i])==(4,3*N+i)
            assert hist.best(models[i],[0,m+2,i])==(4,3*N+m+1)
            assert hist.best(models[i],[0,i,i])==(4,3*N+i)
            assert hist.best(models[0],[0,i,i])==(4,3*N+m+2)
        hit=set()
        for n in [2,3]:
            for w in product(range(N),repeat=n):
                answers=[hist.best(t,w) for t in models]
                assert len({z[0] for z in answers})==1
                moved=[a for a,z in enumerate(answers) if z!=answers[0]]
                tag=next((x for x in w if x not in (0,m+2)),1)
                assert not moved or moved==[tag]
                hit.update(moved)
                tests+=1
        assert hit==set(range(1,m+1))
    assert int(next(lines))==2 and json.loads(next(lines))==[c]
    assert json.loads(next(lines))==[c] and not list(lines)
    print("words",tests,"all graph winners, BFS, common cache m=1..5")
    print("signed sets via ordinary queries and chain control passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="graph-check-") as folder:
        run(Path(folder))
