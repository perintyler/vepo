"""Recompute the 17-clause file on all six-bit assignments."""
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
        compile_unit("SmallMinimum")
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

from alternating_control import lcs
from adaptive_five_control import PRELUDE
from six_search_control import VALS,solve

def collect(where,build):
    src="import SmallMinimum"+PRELUDE+OPEN+"""
#eval do
  IO.println [sampleClauses.length,goalSix.length,(labels fileSix).length]
  for x in List.range 64 do inspectFile sampleClauses [] (input x)
"""
    got=iter(execute(src,where,build))
    assert json.loads(next(got))==[17,34,6]
    target=[0,1]*17
    words={"target":target}
    costs=[]
    for i,a in enumerate(VALS):
        w=json.loads(next(got))
        c=int(next(got))
        assert len(w)==61 and c==35+2*a==95-2*lcs(w,target)
        costs.append(c)
        words[f"case-{i}"]=w
    assert next(got,None) is None
    assert solve(tuple(costs))==((3,6),(4,5))
    return words,costs

def run(where,build=True):
    words,costs=collect(where,build)
    assert min(costs)==27 and max(costs)==41
    print("17 clauses, 34 target and 61 source records, 64 prices and exact frontier")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="six-file-") as folder:
        run(Path(folder))
