"""Exact occupancy increments and the common-transcript lower bound."""
from itertools import product
from pathlib import Path
from collections import Counter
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
        compile_unit("MarginalLower")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def gain(xs,b):
    c=Counter(xs)
    return sum((len(xs)-c[x])**b for x in xs)

def occupied(xs,b):
    return sum(len(set(w)) for w in product(xs,repeat=b))

def run(where,build=True):
    total=0
    for t in range(1,5):
        for xs in product(range(3),repeat=t):
            for b in range(4):
                assert occupied(xs,b+1)-t*occupied(xs,b)==gain(xs,b)
                total+=1
    # Tight two-world error sum. Randomize only on the common samples.
    for n in range(6):
        bad=0
        for tail in [3,4]:
            for sample in product((0,1,2,tail),repeat=n):
                for seed in [3,4]:
                    guess=next((x for x in sample if x>2),seed)
                    bad+=guess!=tail
        assert bad==2*3**n
    src="""import MarginalLower
open Occupancy.Marginal
#eval do
  for b in [0,1,2,5] do
    IO.println (gain [0,0,0,1] b)
"""
    assert list(map(int,execute(src,where,build)))==[gain([0,0,0,1],b) for b in [0,1,2,5]]
    print("increment identities",total,"exact coupling through five draws")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="marginal-") as folder:
        run(Path(folder))
