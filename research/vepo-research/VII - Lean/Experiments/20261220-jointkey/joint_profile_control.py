"""Coarsest joint codes compared with pairwise count products."""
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
        compile_unit("JointSmallest")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import JointSmallest
open Occupancy.Posterior.Combined
#eval do
  for i in List.range 27 do
    for j in List.range 27 do
      let pop := fun r : Nat => List.replicate (r%3) 0 ++ List.replicate (r/3%3) 1 ++ List.replicate (r/9) 2
      for k in [0,1] do
        let code := joint [i,j] pop (fun x : Nat => x*k%2)
        IO.println (((pop i ++ pop j).map code).eraseDups.length)
"""
    expected=[]
    for i,j,k in product(range(27),range(27),range(2)):
        cells=[]
        for x in range(3):
            a,b=i//3**x%3,j//3**x%3
            if a+b and not any(k*x%2==c and a*v==b*u for c,u,v in cells):
                cells.append((k*x%2,a,b))
        expected.append(len(cells))
    assert list(map(int,execute(src,where,build)))==expected
    print("joint size controls",len(expected),"widths",sorted(set(expected)))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="joint-") as folder:
        run(Path(folder))
