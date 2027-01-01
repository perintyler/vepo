"""Compare fixed support size and both leaf conventions."""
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
        compile_unit("GuardEmbed")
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
from guard_sim_control import solve


def run(where,build=True):
    src="import GuardEmbed"+OPEN+"""
def repeatTree : Plan := .ask 0 (.ask 0 .leaf (.ask 1 .leaf .leaf)) .leaf
#eval do
  let q := prune repeatTree [] (input 0)
  IO.println [depth repeatTree,leaves repeatTree,visits repeatTree,depth q,leaves q]
"""
    got=iter(execute(src,where,build))
    assert json.loads(next(got))==[3,4,2,1,2] and next(got,None) is None
    for t in product((-1,1),repeat=4):
        n=sum(any(t[x]!=t[x^(1<<j)] for x in range(4)) for j in range(2))
        vals=guarded(t)
        assert optima(vals)==(frontier(t)[0][0],n)
        assert solve(tuple(vals))==frontier(t)
    assert all(ready([v for x,v in enumerate(guarded([0,1])) if x&2==b]) for b in (0,2))
    print("16 exact supports and budgets. A guard-only list can pass without fixing the table.")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="guard-support-") as folder:
        run(Path(folder))
