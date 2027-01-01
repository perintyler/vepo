"""Check the necessary bounds for incompatible budgets."""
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
        compile_unit("SmallSix")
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
from six_search_control import VALS

def run(where,build=True):
    src="import SmallSix"+OPEN+"""
#eval do
  for s in List.range 7 do
    IO.println [s-2,depth (allBits (List.range (s-2)))]
"""
    got=iter(execute(src,where,build))
    for s in range(7):
        cap=max(0,s-2)
        assert json.loads(next(got))==[cap,cap]
        gaps=[(d,k) for d in range(cap) for k in range(d+2,1<<d)]
        assert gaps==([] if s<6 else [(3,5),(3,6),(3,7)])
    assert next(got,None) is None
    tested=0
    for mask,v,b in branches(VALS):
        if mask:
            assert len(solve(tuple(b)))==1
            tested+=1
    print(tested,"proper restrictions have no gap. First possible bound pairs (3,5), (3,6), (3,7)")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="six-bound-") as folder:
        run(Path(folder))
