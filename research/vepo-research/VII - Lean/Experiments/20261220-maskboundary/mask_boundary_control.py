"""Check the sharp state-size and nonzero mask conditions with exact rank."""
from itertools import product
from schedule_cover_control import rank,packed,covers,eligible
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
        compile_unit("MaskPrice")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def cases():
    for m in range(1,4):
        for ms in product(list(product(range(2),repeat=2)),repeat=m):
            nz=[a for a in ms if any(a)]
            clear=rank(nz)==len(nz)
            for n in (1,2,3):
                one=(1,)*n
                p=tuple(int(i==0) for i in range(n))
                q=tuple(int(i==1) for i in range(n))
                both=tuple(x+y for x,y in zip(p,q))
                yield ms,n,clear,one,p,q,both

def run(where,build=True):
    total=failed=0
    for ms,n,clear,one,p,q,both in cases():
        breaks=False
        for j,a in enumerate(ms):
            bs=[(b,[one,p if i==j else q]) for i,b in enumerate(ms)]
            extra=(a,[one,both])
            free=covers(packed(bs),packed([extra]))
            cheap=eligible(bs,extra)
            assert free or not cheap
            breaks|=free!=cheap
            total+=1
        assert breaks==(n>2 and not clear)
        failed+=breaks
    a=(1,0)
    lone=[(a,[(1,0)]),(a,[(0,1)])]
    want=(a,[(1,1)])
    assert covers(packed(lone),packed([want])) and not eligible(lone,want)
    assert eligible(lone,((0,1),[]))
    src="""import MaskPrice
open Shared.Schedule
#eval do
  for t in [false,true] do
    IO.println ((pairTest (fun b : Bool => b)).map fun (f : Bool → Rat) =>
      if f t=1 then 1 else 0)
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[1,0],[1,1]]
    print("indexed candidates",total,"mask lists with obstruction",failed,"nonunital failure checked")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="mask-cover-") as folder:
        run(Path(folder))
