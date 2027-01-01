"""Compare Boolean clauses, rendered records and exact edit costs."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

from alternating_control import lcs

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
        compile_unit("AdaptiveCompact")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




PRELUDE="""
open CutModel CutModel.Alignment CutModel.Alignment.Residual CutModel.Alignment.Residual.Alternating
def letters (cs : Formula) (ls : Clause) (x : Bits) :=
  (render (file cs ls) x).map (fun c => if c=a then 0 else 1)
def assignment (n : Nat) : Bits := fun i => n.testBit i
def inspectFile (cs : Formula) (ls : Clause) (x : Bits) : IO Unit := do
  let w := render (file cs ls) x
  let t := target cs.length
  IO.println (letters cs ls x)
  IO.println (w.length+t.length-2*fast w t)
"""

def dist(w,m):
    return len(w)+2*m-2*lcs(w,[0,1]*m)


def active(k,x):
    return [0]+([2] if x&1 and k==3 else [1] if not x&1 and k>=2 else []) if k else []


def amount(k,x):
    return 2*sum(x>>(3*j)&7==3 for j in active(k,x))


def run(where,build=True):
    src="import AdaptiveCompact"+PRELUDE+"""
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.Sharp
def node : Plan := .ask 0 .leaf .leaf
#eval do
  for p in [Plan.leaf,node,.ask 0 node .leaf,.ask 0 node node] do
    let cs := script p 0
    IO.println (cs.map List.length)
    for x in List.range (2^(3*size p)) do
      inspectFile cs [] (assignment x)
"""
    got=iter(execute(src,where,build))
    n=0
    for k in range(4):
        cs=[[(0,0),(1,0),(2,1)],[(0,1),(3,0),(4,0),(5,1)],
            [(0,0),(6,0),(7,0),(8,1)]][:k]
        assert json.loads(next(got))==list(map(len,cs))
        vol=sum(map(len,cs))
        for x in range(1<<(3*k)):
            runs=[sum((x>>i)&1==b for i,b in c) for c in cs]
            w=sum(([0]*a+[1] for a in runs),[])+[0]*(vol-sum(runs))
            assert w==json.loads(next(got))
            assert int(next(got))==dist(w,k)==vol-k+amount(k,x)
            assert len(w)==vol+k<=k*(min(k,2)+3)
            n+=1
    assert next(got,None) is None
    print(n,"compact words and distances through 9 bits, full example target 6 rendered 14")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="compact-tree-") as folder:
        run(Path(folder))
