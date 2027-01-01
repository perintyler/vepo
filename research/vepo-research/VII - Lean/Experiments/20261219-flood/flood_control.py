"""Exact budgets compared with independent tiny graphs and chain controls."""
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
        compile_unit("FloodSolve")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    with tempfile.TemporaryDirectory(prefix="flood-history-") as folder:
        root,a,c=hist.extracted(Path(folder))
    excerpt=hist.program(root,a,c)
    from itertools import product
    tables=list(product(range(3),repeat=4))
    def signature(t):
        data={x:{j:t[2*x+j]-1 for j in range(2) if t[2*x+j]} for x in range(2)}
        return tuple(hist.best(data,w) for w in [[0,0],[1,1],[0,1],[0,0,1],[0,1,1]])
    labels=[signature(t) for t in tables]
    def width(i,j):
        for k in range(3):
            seen={i}
            todo=[i]
            while todo:
                z=todo.pop()
                for y,t in enumerate(tables):
                    if y not in seen and labels[y]==labels[i] and sum(a!=b for a,b in zip(t,tables[z]))<=k:
                        seen.add(y)
                        todo.append(y)
            if j in seen:
                return k
        return 9
    def encode(i):
        return sum(k*3**j for j,k in enumerate(tables[i]))
    pairs=[(i,j) for i in range(81) for j in range(i+1,81) if labels[i]==labels[j]][::7]
    pairs+=[(0,0),(0,80),(80,71)]
    src="""
import FloodSolve
open Envelope Envelope.Winners Envelope.SearchWidth
def result (ids ts : Word) (t u : Table) := (solve Guarded.localQuery ids ts t u).getD 9
""" + excerpt[excerpt.index("def table"):excerpt.index("def examine")]+"""
def trials : List (List Nat) := """ + str([[encode(i),encode(j)] for i,j in pairs])+"""
#eval do
  for p in trials do
    IO.println (result [2,3,2] [0,1,1] (table p[0]!) (table p[1]!))
#eval result [] [0,1] (table 0) (table 80)
#eval result [2,3] [] (table 0) (table 80)
#eval result [3,4] [0,1,2] (Atomic.star false) (Atomic.star true)
""" + excerpt[excerpt.index("def native"):excerpt.index("def compareNative")]+ f"""
def noBase : Table := fun x i => if i={root} then none else native 1 x i
#eval result [{a},{c}] [0,1,2] (native 1) noBase
#eval result [{a},{c}] [0,1,2] (native 1) (native 2)
"""
    answers=list(map(int,execute(src,where,build)))
    expected=[width(i,j) for i,j in pairs]
    assert answers==expected+[0,0,2,1,9],(answers,expected)
    print("BFS",len(pairs),"budgets",expected)
    print("empty grids, atomic tie, chain deletion and live edit",answers[-5:])


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="flood-check-") as folder:
        run(Path(folder))
