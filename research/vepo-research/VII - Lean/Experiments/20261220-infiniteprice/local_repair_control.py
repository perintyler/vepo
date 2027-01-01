"""Check the local cost formula against exhaustive repair and tagged rank."""
from row_repair_control import subsets
from fiber_tag_control import price,product,rank,aug
from functools import cache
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
        compile_unit("LocalExamples")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def prediction(fs,schedules):
    cost=sum(rank(schedules)-rank(f) for f in fs)
    toll=int(bool(fs) and aug(schedules)>rank(schedules) and all(aug(f)==rank(f) for f in fs))
    return cost,toll

def run(where,build=True):
    schedules=((1,0),(0,1),(1,1))
    universe=tuple(product(range(2),schedules))
    masks=list(subsets(universe))
    @cache
    def cost(p):
        fs=[[s for y,s in p if y==x] for x in range(2)]
        loss=prediction(fs,schedules)
        assert sum(loss)==5-price(fs,[[(1,0)]]*2)
        return sum(loss)
    total=feasible=0
    for p,q in product(masks,repeat=2):
        costs=[len(a) for a in subsets(q) if cost(frozenset(p+a))==0]
        assert bool(costs)==(cost(frozenset(p+q))==0)
        if costs:
            assert min(costs)==cost(frozenset(p))
            feasible+=1
        total+=1
    one=((0,),(1,))
    assert prediction([],one)==(0,0)
    assert prediction([[]],one)==(1,1)
    assert prediction([[(0,)]],one)==(1,0)
    for n in range(1,17):
        assert prediction([[(1,)]]*n,one)==(0,1)
        assert prediction([[]]*n,one)==(n,1)
    src="""import LocalExamples
open Shared.Schedule Shared.Schedule.Deficit
#eval do
  for b in [false,true] do
    IO.println (if test gate b=1 then 1 else 0)
"""
    assert list(map(int,execute(src,where,build)))==[0,1]
    print("local prices",total,"attained",feasible,"single-mask families through 16")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="local-") as folder:
        run(Path(folder))
