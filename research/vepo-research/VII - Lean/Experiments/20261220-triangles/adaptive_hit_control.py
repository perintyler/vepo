"""Compare gated node costs and independently check fixed-set obstructions."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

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
        compile_unit("AdaptiveLower")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache

PRE="""
open CutModel CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.Sharp
def one : Plan := .ask 0 .leaf .leaf
def arm : Plan := .ask 0 one .leaf
def full : Plan := .ask 0 one one
def assignment (n : Nat) : Bits := fun i => n.testBit i
"""


def active(k,x):
    return [0]+([2] if x&1 and k==3 else [1] if not x&1 and k>=2 else []) if k else []


def amount(k,x):
    return 2*sum(x>>(3*j)&7==3 for j in active(k,x))


def run(where,build=True):
    src="import AdaptiveLower"+PRE+"""
#eval do
  for x in List.range 512 do
    IO.println (trail full 0 (assignment x))
    IO.println (bill full 0 (assignment x))
"""
    got=iter(execute(src,where,build))
    costs=[]
    for x in range(512):
        assert json.loads(next(got))==active(3,x)
        costs.append(int(next(got)))
        assert costs[-1]==amount(3,x)
    assert next(got,None) is None

    def diff(j,x):
        a,b=2<<(3*j),4<<(3*j)
        u=x&~(a|b)
        return costs[u]+costs[u|a|b]-costs[u|a]-costs[u|b]

    for x,j in product(range(512),range(3)):
        assert diff(j,x)==(-2 if j in active(3,x) and x>>(3*j)&1 else 0)
    for i,h in combinations(range(9),2):
        j=next(v for v in range(3) if v not in [i//3,h//3])
        x=int(j==2)
        assert diff(j,x)!=diff(j,x^(1<<(3*j)))
    print("512 paths and costs, 1536 mixed differences, 36 obstructed fixed pairs")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="adaptive-hit-") as folder:
        run(Path(folder))
