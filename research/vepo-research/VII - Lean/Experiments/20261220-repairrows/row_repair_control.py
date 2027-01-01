"""Exhaust recovery, saturation and positional deletion on a dependent design."""
from itertools import product,combinations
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
        compile_unit("RepairBound")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def subsets(rows):
    for size in range(len(rows)+1):
        yield from combinations(rows,size)

def run(where,build=True):
    rows=((1,0),(0,1),(1,1),(0,0))
    total=complete=minimal=0
    for p,q in product(list(subsets(rows)),repeat=2):
        goal=rank(p+q)
        sizes=[]
        for chosen in subsets(q):
            total+=1
            value=rank(p+chosen)
            terminal=all(rank(p+chosen+(x,))==value for x in q)
            assert terminal==(value==goal)
            essential=all(rank(p+chosen[:i]+chosen[i+1:])<value for i in range(len(chosen)))
            assert essential==(value==rank(p)+len(chosen))
            if terminal:
                sizes.append(len(chosen))
                complete+=1
                if essential:
                    minimal+=1
                    assert len(chosen)==goal-rank(p)
        assert min(sizes)==goal-rank(p)
    assert rank([rows[0],rows[0]])==1
    src="""import RepairBound
open Shared.Schedule
#eval do
  for t in [false,true] do
    IO.println (if along (fun b : Bool => !b) (test (fun b => b)) t=1 then 1 else 0)
"""
    assert list(map(int,execute(src,where,build)))==[1,0]
    print("choices",total,"saturated",complete,"minimal",minimal)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="repair-") as folder:
        run(Path(folder))
