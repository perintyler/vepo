"""Compare every partial assignment to independent table recognition."""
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
        compile_unit("RewardReady")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




from reward_file_control import FAMILIES,PRE,dim,price,bias
from adaptive_spectrum_control import ready,optima
from itertools import combinations
from functools import lru_cache


def table(es):
    return [price(es,x) for x in range(1<<dim(es))]

def branches(vals):
    for d in range(len(vals)):
        for v in range(len(vals)):
            if d&v==v:
                yield d,v,[a for x,a in enumerate(vals) if x&d==v]


def run(where,build=True):
    src="import RewardReady"+PRE+"""
#eval do
  for es in families do
    let n := ((es : Graph).flatten.map Nat.succ).foldl max 0
    IO.println ((List.range (2^n)).map (fun x => penalty es (assignment x)))
"""
    got=iter(execute(src,where,build))
    yes=no=0
    for es in FAMILIES:
        vals=table(es)
        assert [a+bias(es) for a in json.loads(next(got))]==vals
        for d,v,b in branches(vals):
            ok=all(any(d>>i&1 and not v>>i&1 for i in e)
                   or sum(not (d>>i&1) for i in set(e))<=2 for e in es)
            assert ready(b)==ok
            yes+=ok
            no+=not ok
    assert next(got,None) is None and yes and no
    print(yes,"ready and",no,"rejected restrictions")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="reward-pin-") as folder:
        run(Path(folder))
