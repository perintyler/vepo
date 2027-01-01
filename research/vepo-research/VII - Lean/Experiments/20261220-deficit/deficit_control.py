"""Check exact loss increments for restrictions and all binary columns on three points."""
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
        compile_unit("DeficitLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def project(cols,mask):
    return [tuple(x for x,b in zip(f,mask) if b) for f in cols]

def run(where,build=True):
    total=added=unchanged=0
    examples=list(product(range(2),repeat=3))
    for mask in examples:
        for g,h in product(examples,repeat=2):
            old=[g,h]
            before=rank(old)
            base=rank(project(old,mask))
            for f in examples:
                new=old+[f]
                full=rank(new)
                after=rank(project(new,mask))
                delta=(full-after)-(before-base)
                assert delta==int(full>before and after==base)
                total+=1
                added+=delta
                unchanged+=full>before and not delta
    assert rank(project([(0,1)],(1,0)))==0
    assert rank(project([(0,1),(1,0)],(1,0)))==1
    src="""import DeficitLaw
open Shared.Schedule
#eval do
  for s in [false,true] do
    IO.println ((imageCols (fun _ : Unit => s)
      [test (fun b : Bool => b),test (fun b : Bool => !b)]).map
      fun (f : Unit → Rat) => if f ()=1 then 1 else 0)
"""
    assert [json.loads(s) for s in execute(src,where,build)]==[[0,1],[1,0]]
    print("extensions",total,"extra loss",added,"strict growth at unchanged loss",unchanged)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="deficit-") as folder:
        run(Path(folder))
