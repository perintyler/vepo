"""Check both six-bit candidates by explicit table recognition."""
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
        compile_unit("SmallTable")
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
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SmallConflict
"""

from guard_sim_control import solve
from leaf_route_control import least

VALS=[0,0,0,0,0,1,0,1,0,0,0,0,0,0,1,1,0,1,-1,0,0,2,-1,1,0,0,-2,-1,-1,0,-2,0,0,0,0,0,-1,0,-1,0,0,1,-1,0,-1,1,-2,0,0,2,-1,1,-2,1,-3,0,0,3,-2,1,-2,2,-4,0]
REDUCED=[0,0,0,0,0,1,0,1,0,0,0,0,0,0,1,1,0,0,0,0,0,1,0,1,0,-1,-1,-1,-1,-1,-1,0,0,0,0,0,0,1,0,1,0,0,0,0,0,1,0,1,0,0,0,0,-1,0,-1,0,0,-1,0,-1,-1,-1,-1,-1]


def run(where,build=True):
    src="import SmallTable"+OPEN+"""
#eval IO.println ((List.range 64).map (fun i => six (input i)))
"""
    got=iter(execute(src,where,build))
    assert json.loads(next(got))==VALS and next(got,None) is None
    for vals,k in [(VALS,5),(REDUCED,6)]:
        assert solve(tuple(vals))==((3,k+1),(4,k))
        assert optima(vals)==(3,4) and least(tuple(vals))==k
        assert sum(1 for _ in branches(vals))==729
    assert solve(tuple([0]*64))==((0,1),)
    print("Both six-label candidates. (3,6) and (4,5), reduced terms (3,7) and (4,6).")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="six-search-") as folder:
        run(Path(folder))
