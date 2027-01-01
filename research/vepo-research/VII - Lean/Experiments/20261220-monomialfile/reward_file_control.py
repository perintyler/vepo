"""Verify group rewards by independent prefix alignment."""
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
        compile_unit("RewardSize")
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



from itertools import combinations
from adaptive_spectrum_control import ready,optima

FAMILIES=[[],[[]],[[0]],[[0,0,2]],[[0,1],[1,2]],[[0,1,2]],
          [[1,0,2],[2,0,1]],[[],[0,1,2,3]],[[0,1,2],[0,3,4]],
          [[0,1,2],[3,4,5]],[[0,1,2,3,4,5]],[[0,0,1,2],[2,3,4,5]]]

PRE=PRELUDE+"""
open CutModel.Alignment.Residual.PairwiseCost.Triples
open CutModel.Alignment.Residual.PairwiseCost.Triples.Rewards
def families : List Graph := INPUT
""".replace("INPUT",str(FAMILIES))

def dim(es):
    return 1+max((i for e in es for i in e),default=-1)

def bias(es):
    return sum(len(e)*(len(e)-1)//2 for e in es)

def price(es,x):
    return bias(es)+2*sum(any(not (x>>i&1) for i in e) for e in es)


def run(where,build=True):
    src="import RewardSize"+PRE+"""
#eval do
  for es in families do
    let n := ((es : Graph).flatten.map Nat.succ).foldl max 0
    for x in List.range (2^n) do inspectFile (Rewards.layout es) [] (assignment x)
"""
    got=iter(execute(src,where,build))
    cnt=0
    for es in FAMILIES:
        m=sum(map(len,es))
        for x in range(1<<dim(es)):
            w=json.loads(next(got))
            assert len(w)==bias(es)+2*m
            assert int(next(got))==price(es,x)==dist(w,m)
            cnt+=1
    assert next(got,None) is None
    print(cnt,"rendered assignments and distances including repeated labels, overlap and empty groups")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="reward-layout-") as folder:
        run(Path(folder))
