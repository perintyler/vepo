"""Verify all assignments of the eleven-label model and sample guard shortcuts."""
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
        compile_unit("GuardExample")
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


def run(where,build=True):
    src="import GuardExample"+OPEN+"""
#eval do
  for y in List.range 64 do
    IO.println ((List.range 32).map (fun x => layer table (List.range' 5 6) (input (x+32*y))))
"""
    got=iter(execute(src,where,build))
    t=tuple(2010131199>>i&1 for i in range(32))
    vals=guarded(t)
    assert sum((json.loads(next(got)) for _ in range(64)),[])==vals
    assert next(got,None) is None and frontier(t)==((4,12),(5,11))
    count=0
    for mask,v,b in branches(t):
        for y in (0,1,5,15):
            block=[vals[32*(y+16*j)+x] for j in range(4) for x in range(32) if x&mask==v]
            assert ready(block)==(len(set(b))==1)
            count+=1
    assert ready(vals[:32]) and not ready(vals)
    print("2048 guarded assignments and",count,"two-free-guard restrictions plus escape controls")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="guard-example-") as folder:
        run(Path(folder))
