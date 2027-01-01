"""Compute exact tradeoffs for the guarded table by independent leaf recognition."""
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
        compile_unit("GuardSim")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



from adaptive_spectrum_control import ready,optima
from reward_pin_control import branches
from leaf_route_control import PRE

OPEN=PRE+"""
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.Guarded
"""

from guard_quadratic_control import guarded
from guard_table_control import frontier


@lru_cache(None)
def solve(vals):
    if ready(vals):
        return ((0,1),)
    pairs=set()
    for j in range(len(vals).bit_length()-1):
        l,r=(solve(tuple(v for i,v in enumerate(vals) if i>>j&1==b)) for b in range(2))
        pairs.update((max(a,c)+1,b+d) for (a,b),(c,d) in product(l,r))
    return tuple(sorted((d,k) for d,k in pairs if not any(a<=d and b<=k and (a,b)!=(d,k) for a,b in pairs)))


def run(where,build=True):
    src="import GuardSim"+OPEN+"""
#eval do
  for n in List.range 7 do
    let p := allBits (List.range n)
    IO.println [depth p,leaves p]
  IO.println (spare [0,1] [0,4,3,3,0])
  IO.println (extend [0] (input 1) 0 false 0)
"""
    got=iter(execute(src,where,build))
    for i in range(7):
        assert json.loads(next(got))==[i,1<<i]
    assert next(got)=="3" and next(got)=="true" and next(got,None) is None
    for t in product(range(-1,2),repeat=4):
        assert solve(tuple(guarded(t)))==frontier(t)
    print("81 signed tables, full trees through six bits, repeated query and spare accounting")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="guard-simulation-") as folder:
        run(Path(folder))
