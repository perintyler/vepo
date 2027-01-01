"""Verify the encoded three-bit file against independent alignment."""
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
        compile_unit("GuardFile")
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

from alternating_control import lcs
from guard_quadratic_control import guarded


def run(where,build=True):
    src="import GuardFile"+OPEN+"""
open CutModel.Alignment CutModel.Alignment.Residual CutModel.Alignment.Residual.Alternating
def oneBit : Energy := fun x => if x 0 then 1 else 0
def cs := clauses [0,1,2] (layer oneBit [1,2])
#eval do
  IO.println [Int.ofNat cs.length,costShift [0,1,2] (layer oneBit [1,2])]
  for x in List.range 8 do
    let w := render (file cs []) (input x)
    IO.println (w.map (fun c => if c=a then 0 else 1))
    IO.println (w.length+2*cs.length-2*CutModel.Alignment.fast w (target cs.length))
"""
    got=iter(execute(src,where,build))
    m,c=json.loads(next(got))
    for v in guarded([0,1]):
        w=json.loads(next(got))
        assert int(next(got))==len(w)+2*m-2*lcs(w,[0,1]*m)==c+2*v
    assert next(got,None) is None
    print("Eight encoded distances, target",2*m,"offset",c)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="guard-align-") as folder:
        run(Path(folder))
