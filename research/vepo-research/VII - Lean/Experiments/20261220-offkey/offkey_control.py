"""Enumerate off-key simulators on the seven-position example."""
from collections import Counter
from itertools import product
from pathlib import Path
import os
import re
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
        compile_unit("RestoreCounter")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import RestoreCounter
open Occupancy.Posterior.Restore
#eval do
  IO.println (cost [()] data merge)
  for x in bag do
    for y in rows (merge x) do
      IO.println y
"""
    q=list(map(int,execute(src,where,build)))
    bag=[0,0,0,1,2,2,3]
    keys=[max(x-1,0) for x in bag]
    assert q[0]==4 and Counter(q[1:])==Counter(bag*2)
    def count(d):
        target=Counter(bag*d)
        return sum(Counter(y for k in keys for y in r[k*d:(k+1)*d])==target
                   for r in product(range(4),repeat=3*d))
    assert count(1)==0 and (k:=count(2))>0
    print("4096 two-seed rows,",k,"exact, none at one, on-key minimum four")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="offkey-") as folder:
        run(Path(folder))
