"""Search across all support partitions on a three-report sample."""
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
        compile_unit("JointChoose")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import JointChoose
open Occupancy.Posterior.Combined
#eval do
  for d in [1,2,3,4,5,6] do
    let q := chooseKey [()] triple same d
    IO.println (q.map (fun f => ((triple ()).map f).eraseDups.length) |>.getD 0)
  IO.println (chooseKey ([] : List Unit) triple same 2).isSome
  let t := chooseKey [()] triple same 3
  IO.println (t.map (fun f : Nat → Option Nat => (f 0).isNone) |>.getD false)
  let pair := fun b : Bool => if b then [0] else [1]
  let q := chooseKey [true,false] pair same 2
  IO.println (q.map (fun f : Nat → Option Nat => decide (f 0=f 1)) |>.getD true)
"""
    ref=[]
    for d in range(1,7):
        cells=[]
        for k in product(range(3),repeat=3):
            if all(d%k.count(x)==0 for x in k):
                cells.append((len(set(k)),{(x,y) for x,y in product(range(3),repeat=2) if k[x]==k[y]}))
        ref.append(next((n for n,b in cells if all(a<=b for _,a in cells)),0))
    assert ref==[3,0,1,0,3,1]
    assert execute(src,where,build)==[str(x) for x in ref]+["true","true","false"]
    print("coarsest widths, zero means impossible",ref,"empty accepted, inner none labels valid, concentrated rows split")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="choose-") as folder:
        run(Path(folder))
