"""Check local separation on every relation between two states and two bits."""
from itertools import product
from cut_price_control import rank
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
        compile_unit("FiberLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def relations(schedules):
    subsets=[[s for s,b in zip(schedules,mask) if b]
             for mask in product(range(2),repeat=len(schedules))]
    return product(subsets,repeat=2)

def local(schedules,fibers):
    return all(rank(rows)==rank(schedules) for rows in fibers)

def products(fibers):
    return rank([[v*int(x==y) for y in range(len(fibers)) for v in s]
                 for x,rows in enumerate(fibers) for s in rows])

def run(where,build=True):
    schedules=list(product(range(2),repeat=2))
    full=products([schedules]*2)
    total=ok=0
    for fs in relations(schedules):
        total+=1
        keep=products(fs)==full
        assert keep==local(schedules,fs)
        ok+=keep
    # Both projections onto, all constant local tests pass.
    fs=[[(1,0)],[(0,0),(0,1),(1,1)]]
    assert rank(fs[0]+fs[1])==2 and products(fs)==3<full
    src="""import FiberLaw
open Shared.Schedule
#eval do
  for x in [false,true] do
    for s in [false,true] do
      IO.println (if tensor (test (fun b : Bool => b))
        (test (fun b : Bool => !b)) (x,s)=1 then 1 else 0)
"""
    assert list(map(int,execute(src,where,build)))==[0,1,0,0]
    print("relations",total,"no loss",ok,"constant-only miss",full,products(fs))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fiber-") as folder:
        run(Path(folder))
