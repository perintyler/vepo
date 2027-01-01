"""Exhaust small Boolean tables and check the five-bit conflict."""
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
        compile_unit("GuardConflict")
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

from functools import cache
from itertools import product
@cache
def frontier(t):
    if min(t)==max(t):return ((0,1),)
    pairs=set()
    for i in range((len(t)-1).bit_length()):
        l,r=(tuple(v for x,v in enumerate(t) if x>>i&1==b) for b in range(2))
        for (a,b),(c,d) in product(frontier(l),frontier(r)):
            pairs.add((1+max(a,c),b+d))
    return tuple(sorted((d,k) for d,k in pairs if not any(a<=d and b<=k and (a,b)!=(d,k) for a,b in pairs)))


def run(where,build=True):
    src="import GuardConflict"+OPEN+"""
#eval do
  IO.println [depth Guarded.fast,leaves Guarded.fast,depth thin,leaves thin]
  IO.println ((List.range 32).map (fun x => table (input x)))
  IO.println [score truth 4 4294967295,score truth 5 4294967295]
"""
    got=iter(execute(src,where,build))
    assert json.loads(next(got))==[4,12,5,11]
    t=tuple(json.loads(next(got)))
    assert sum(v<<i for i,v in enumerate(t))==2010131199
    assert json.loads(next(got))==[12,11] and next(got,None) is None
    assert frontier(t)==((4,12),(5,11))
    for m in range(5):
        for n in range(1<<(1<<m)):
            assert len(frontier(tuple(n>>j&1 for j in range(1<<m))))==1
    print("No Boolean conflict through four bits. Five-bit budgets (4,12) and (5,11).")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="guard-table-") as folder:
        run(Path(folder))
