"""Verify the masked pair witnesses for every ordered triple on a five-bit tree."""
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
        compile_unit("AdaptiveTight")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



from itertools import permutations

PRE="""
open CutModel CutModel.Alignment.Residual.PairwiseCost.Adaptive
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SupportGap
def plan : Plan := .ask 0 (.ask 1 .leaf .leaf) (.ask 2 .leaf .leaf)
def input (n : Nat) : Bits := fun i => n.testBit i
"""

def path(v):
    return (0,2 if v&1 else 1)

def run(where,build=True):
    src="import AdaptiveTight"+PRE+"""
#eval do
  for n in List.range 32 do
    let v := input n
    for i in List.range 5 do
      for j in List.range 5 do
        for k in List.range 5 do
          if i != j && j != k && i != k then
            IO.println ((change v i j k).eval (mask (route v plan) v (pairAt v j k)))
"""
    got=iter(execute(src,where,build))
    n=0
    for v in range(32):
        for i,j,k in permutations(range(5),3):
            assert int(next(got))==(-1 if i in path(v) else 0)
            n+=i in path(v)
    assert next(got,None) is None
    print("1920 probes,",n,"active obstructions and",1920-n,"zero controls")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="adaptive-gates-") as folder:
        run(Path(folder))
