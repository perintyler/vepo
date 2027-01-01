"""Reconstruct all one-hot columns directly, keeping the global constant separate."""
from mask_boundary_control import cases,rank
from schedule_cover_control import covers,span
from itertools import product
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
        compile_unit("MaskEmpty")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def accepts(fields,candidate):
    a,vs=candidate
    return span([m for m,us in fields if covers(us,vs)],a)

def price(n,groups):
    return rank([[int((ts[1][x] if b[s] else -1)==v)
                  for b,ts in groups for v in (-1,0,1)]
                  for x in range(n) for s in range(2)])

def run(where,build=True):
    total=broken=0
    for ms,n,clear,one,p,q,both in cases():
        fails=False
        first=((1,1),[one])
        for j,a in enumerate(ms):
            groups=[(b,[one,p if i==j else q]) for i,b in enumerate(ms)]
            extra=(a,[one,both])
            no_cost=price(n,groups)==price(n,groups+[extra])
            cheap=accepts([first]+groups,extra)
            assert no_cost or not cheap
            fails|=no_cost!=cheap
            total+=1
        assert fails==(n==3 and not clear)
        broken+=fails
    # Empty state space. Every feature is zero and every old field is eligible.
    masks=list(product(range(2),repeat=2))
    empty=0
    for m in range(1,4):
        for ms in product(masks,repeat=m):
            bs=[(b,[(),()]) for b in ms]
            fields=[((1,1),[()])]+bs
            assert price(0,bs)==0
            good=all(accepts(fields,(a,[(),()])) for a in masks)
            assert good==(rank([(1,1),*ms])==2)
            empty+=1
    src="""import MaskEmpty
open Shared.Schedule
#eval do
  for s in [false,true] do
    for x in [false,true] do
      IO.println ((outputs ((fun b : Bool => b),[fun b : Bool => b])).map
        fun (f : Bool × Bool → Rat) => if f (x,s)=1 then 1 else 0)
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[1,0,0],[1,0,0],[0,1,0],[0,0,1]]
    print("one-hot candidates",total,"mask lists with obstruction",broken,"empty state cases",empty)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="tag-boundary-") as folder:
        run(Path(folder))
