"""Verify the depth-three lower certificate independently."""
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
        compile_unit("SmallFrontier")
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

from six_search_control import VALS

def run(where,build=True):
    src="import SmallFrontier"+OPEN+"""
#eval do
  IO.println [depth shallow,leaves shallow,depth spine,leaves spine]
  IO.println (kids [0,1,2,3,4,5] six (test 2))
  IO.println (test 3 [0,1,2,3,4,5] six)
"""
    got=iter(execute(src,where,build))
    assert json.loads(next(got))==[3,6,4,5]
    bad=[]
    @lru_cache(None)
    def dp(mask,v):
        c=[y for x,y in enumerate(VALS) if x&mask==v]
        if mask.bit_count()==3:
            if not ready(c):
                if c[0]+c[3]+c[5]+c[6]==c[1]+c[2]+c[4]+c[7]:
                    bad.append((mask,v))
                return 33
            return 1
        sums=splits(mask,v)
        return 1 if max(sums)==2 else min(33,min(sums))
    def splits(mask,v):
        return [dp(mask|b,v)+dp(mask|b,v|b) for b in (1<<i for i in range(6)) if not b&mask]
    assert json.loads(next(got))==splits(0,0)
    assert int(next(got))==dp(0,0)==6 and bad and next(got,None) is None
    print("All six roots,",len(bad),"three-bit quadratic restrictions fail flips, depth three needs six leaves")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="six-certificate-") as folder:
        run(Path(folder))
