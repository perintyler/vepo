"""Crossing coarsenings with a fixed uniform seed."""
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
        compile_unit("JointNoTop")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import JointNoTop
open Occupancy.Posterior.Combined Occupancy.Posterior.Restore
#eval do
  for d in List.range 6 do
    for a in List.range 3 do
      for b in List.range 3 do
        for c in List.range 3 do
          IO.println (feasible [()] triple (fun x => [a,b,c][x]?.getD 0) (d+1))
"""
    ref=[]
    existence=[]
    for d in range(1,7):
        allowed=[]
        for k in product(range(3),repeat=3):
            ok=all(d%k.count(t)==0 for t in k)
            ref.append(ok)
            if ok:
                allowed.append({(x,y) for x,y in product(range(3),repeat=2) if k[x]==k[y]})
        existence.append(any(all(a<=b for a in allowed) for b in allowed))
    assert existence==[True,False,True,False,True,True]
    assert execute(src,where,build)==[str(x).lower() for x in ref]
    print("162 uniform tests, coarsest exists D=1..6",existence)

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fixedseed-") as folder:
        run(Path(folder))
