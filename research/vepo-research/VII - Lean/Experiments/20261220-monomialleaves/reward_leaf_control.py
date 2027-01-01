"""Minimize leaves directly over restrictions with no disjointness assumptions."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

from alternating_control import lcs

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
        compile_unit("RewardVisits")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from reward_file_control import FAMILIES,PRE,dim,price,bias
from adaptive_spectrum_control import ready,optima
from itertools import combinations
from functools import lru_cache


from reward_pin_control import table
from math import prod


@lru_cache(None)
def least(vals):
    if ready(vals):
        return 1
    return min(sum(least(tuple(v for i,v in enumerate(vals) if i>>j&1==b))
                   for b in range(2)) for j in range(len(vals).bit_length()-1))


def run(where,build=True):
    src="import RewardVisits"+PRE+"""
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
def again : Plan := .ask 0 (.ask 0 .leaf .leaf) .leaf
#eval do
  IO.println [leaves again, reachableLeaves again [] base]
  IO.println (families.map Rewards.weight)
"""
    got=iter(execute(src,where,build))
    assert json.loads(next(got))==[3,2]
    vals=json.loads(next(got))
    assert next(got,None) is None and len(vals)==len(FAMILIES)
    cases=0
    for es,w in zip(FAMILIES,vals,strict=True):
        assert w==prod(max(1,len(e)-1) for e in es)
        n=least(tuple(table(es)))
        if len(set(sum(es,[])))==sum(map(len,es)):
            assert n==w
            cases+=1
        if es==[[0,1,2],[0,3,4]]:
            assert n==2 and w==4
        if es==[list(range(6))]:
            assert n==5
    print(cases,"disjoint cases, shared hub drops 4 to 2, repeated query 3 vs 2 leaves")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="reward-leaves-") as folder:
        run(Path(folder))
