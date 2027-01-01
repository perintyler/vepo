"""Exhaust source and auxiliary assignments against the star construction."""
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
        compile_unit("RewardCut")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from reward_file_control import FAMILIES,PRE,dim,price,bias
from adaptive_spectrum_control import ready,optima
from itertools import combinations
from functools import lru_cache


def run(where,build=True):
    src="import RewardCut"+PRE+"""
#eval do
  for es in families do
    let n := ((es : Graph).flatten.map Nat.succ).foldl max 0
    IO.println (network es 0).length
    for x in List.range (2^n) do
      IO.println ((List.range (2^es.length)).map (fun h =>
        CutModel.value (Rewards.net es) (assignment x) (assignment h)))
"""
    got=iter(execute(src,where,build))
    count=0
    for es in FAMILIES:
        assert int(next(got))==len(es)+sum(map(len,es))
        for x in range(1<<dim(es)):
            vals=json.loads(next(got))
            assert vals==[bias(es)+sum(2*sum(not (x>>i&1) for i in e) if (h>>j&1) else 2
                          for j,e in enumerate(es)) for h in range(1<<len(es))]
            assert min(vals)==price(es,x)
            count+=len(vals)
    assert next(got,None) is None
    print(count,"cuts, including off-optimum auxiliaries and arc counts")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="reward-cut-") as folder:
        run(Path(folder))
