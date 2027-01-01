"""Test exact packet eligibility by independent rational elimination."""
from itertools import product
from cut_price_control import rank
import os
import re
import json
import subprocess
import tempfile
from pathlib import Path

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
        compile_unit("ScheduleRepeat")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def span(rows,w):
    return rank(rows+[w])==rank(rows)

def covers(rows,cols):
    return rank(rows+cols)==rank(rows)

def packed(bs):
    return [[c*v for c in a for v in t] for a,fs in bs for t in fs]

def eligible(bs,b):
    a,fs=b
    return not any(map(any,fs)) or span([m for m,vs in bs if covers(vs,fs)],a)

def run(where,build=True):
    one=(1,1,1)
    p=(1,0,0)
    q=(0,1,0)
    z=(0,0,0)
    tests=[[],[z],[p],[q],[one],[one,p],[one,q],[p,q]]
    masks=[(1,0),(0,1),(1,1),(0,0),(2,-1)]
    total=0
    saved=0
    for u,v in product(tests,repeat=2):
        bs=[(masks[0],u),(masks[1],v)]
        base=packed(bs)
        for b in product(masks,tests):
            yes=eligible(bs,b)
            assert covers(base,packed([b]))==yes
            total+=1
            saved+=yes
    a=masks[0]
    b=(a,[p,q])
    repeated=[(a,[p]),(a,[q])]
    assert covers(packed(repeated),packed([b])) and not eligible(repeated,b)
    united=[(masks[0],[one,p]),(masks[1],[one])]
    assert not covers(packed(united),packed([(masks[2],[one,p])]))
    src="""import ScheduleRepeat
open Shared.Schedule
#eval do
  for z in [false,true] do
    IO.println ((Shared.Schedule.pack duplicated).map fun (f : Bool × Bool → Rat) => if f (z,false)=1 then 1 else 0)
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[1,0],[0,1]]
    assert total==2560
    print("packets",total,"free extensions",saved,"duplicate-mask obstruction checked")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="eligible-") as folder:
        run(Path(folder))
