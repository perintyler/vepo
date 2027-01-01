"""Cross-check proportionality on all binary samples through two draws."""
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
        compile_unit("RestoreProduct")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import RestoreProduct
open Occupancy.Hall.Seed
#eval do
  let pop := fun i : Nat => (List.replicate (i%3) 0)++(List.replicate (i/3) 1)
  for i in List.range 9 do
    for j in List.range 9 do
      for n in List.range 3 do
        for k in List.range 2 do
          IO.println (Occupancy.Posterior.test [i,j] (Powers.words pop n)
            (List.map (fun x => x*k)))
"""
    expected=[n==0 or k==1 or (i%3)*(j//3)==(j%3)*(i//3)
              for i,j,n,k in product(range(9),range(9),range(3),range(2))]
    assert execute(src,where,build)==[str(x).lower() for x in expected]
    print("draw tests",len(expected),"sufficient",sum(expected))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="productkeys-") as folder:
        run(Path(folder))
