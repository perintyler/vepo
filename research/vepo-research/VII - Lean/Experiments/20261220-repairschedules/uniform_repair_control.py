"""Uniform pair repairs. Compare every allowed subset to the exact formula."""
from row_repair_control import subsets
from fiber_tag_control import product,price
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
        compile_unit("RepairPrice")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    schedules=((1,0),(0,1),(1,1))
    universe=tuple(product(range(2),schedules))
    masks=list(subsets(universe))
    tests=list(product(list(product(range(2),repeat=2)),repeat=2))
    @cache
    def sizes(p):
        fs=[[s for y,s in p if y==x] for x in range(2)]
        return [price(fs,[[a],[b]]) for a,b in tests]
    full=sizes(frozenset(universe))
    total=feasible=0
    for p in masks:
        gaps=[v-u for v,u in zip(full,sizes(frozenset(p)))]
        worst=max(gaps)
        peak=[i for i,g in enumerate(gaps) if g==worst]
        for q in masks:
            possible=sizes(frozenset(p+q))==full
            lengths=[]
            for a in subsets(q):
                total+=1
                costs=sizes(frozenset(p+a))
                ok=costs==full
                assert all((costs[i]==full[i])==ok for i in peak)
                if ok:
                    lengths.append(len(a))
            assert possible==bool(lengths)
            if possible:
                feasible+=1
                assert min(lengths)==worst
    # Exactly one test in one always-ready group. Members need different pairs.
    all_fs=[[(1,)]]*3
    def lost(p):
        fs=[[(1,)] if x in p else [] for x in range(3)]
        return max(price(all_fs,[[t]])-price(fs,[[t]]) for t in product(range(2),repeat=3))
    assert [lost(p) for p in ([0],[0,1],[0,2],[0,1,2])]==[1,1,1,0]
    src="""import RepairPrice
open Shared.Schedule
#eval do
  for b in [false,true] do
    IO.println ((boards [fun b : Bool => b,fun b => !b] [fun x : Bool => x]).map
      (fun (g : Shared.Schedule.Group Bool Bool) => if g.1 b then 1 else 0))
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[0,1],[1,0]]
    print("repair candidates",total,"feasible base/allowed",feasible,"one-test cap misses")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="uniform-") as folder:
        run(Path(folder))
