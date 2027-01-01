"""Cross-check offset decisions with all sign patterns on two-bit squares."""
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
        compile_unit("UnarySolve")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





def run(where,build=True):
    src="""import UnarySolve
open CutModel CutModel.Alignment.Residual.Unary
#eval do
  let values : List Int := [-2,-1,0,1,2]
  for a in values do
    for b in values do
      for c in values do
        for d in values do
          let f := fun x : Bits => if x 1 then (if x 0 then d else c) else (if x 0 then b else a)
          IO.println (solve [0,1] f 2)
          IO.println (decideOne [0,1,1] f)
"""
    expected=[]
    possible=0
    for v in product(range(-2,3),repeat=4):
        def ok(k):
            return min(v)+k>=0 and any(sum(s*(x+k) for s,x in zip(z,v))==0
                                      for z in product((-1,1),repeat=4))
        ks=[k for k in range(-2,5) if ok(k)]
        possible+=bool(ks)
        expected.extend([str(ks),str(bool(ks)).lower()])
    assert execute(src,where,build)==expected
    print("625 two-bit tables,",possible,"feasible, all offset sets checked through four")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="offset-tests-") as folder:
        run(Path(folder))
