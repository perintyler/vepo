"""Check quadratic guards, diagonal terms and a sharp escape."""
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
        compile_unit("GuardDetect")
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

def guarded(t):
    s=len(t).bit_length()-1
    c=-min(min(t),0)
    return [-(v+c)*y.bit_count()**2 for y in range(1<<(s+1)) for v in t]


def run(where,build=True):
    src="import GuardDetect"+OPEN+"""
def two : Energy := fun x => if x 0 && x 1 then 1 else 0
#eval do
  IO.println ((List.range 32).map (fun x => layer two [2,3,4] (input x)))
  IO.println ((List.range 32).map (fun x => wrapped 17 two [2,3,4] (input x)))
"""
    got=iter(execute(src,where,build))
    vals=guarded([0,0,0,1])
    assert json.loads(next(got))==vals
    assert json.loads(next(got))==[17+2*a for a in vals]
    assert next(got,None) is None
    cases=0
    for mask,v,b in branches(vals):
        flat=len({int(x==3) for x in range(4) if x&(mask&3)==v&3})==1
        if (mask>>2).bit_count()<2:
            assert ready(b)==flat
            cases+=1
    assert ready(guarded([0,1])[:4]) and not ready(guarded([0,1]))
    print(cases,"pinned tests with two free guards. One guard can be insufficient.")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="guard-quadratic-") as folder:
        run(Path(folder))
