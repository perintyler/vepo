"""Compare integer likelihood checker against exact conditional shares."""
from fractions import Fraction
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
        compile_unit("PosteriorTest")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import PosteriorTest
open Occupancy.Posterior
#eval do
  let pop := fun i : Nat => (List.replicate (i%3) 0)++(List.replicate ((i/3)%3) 1)++(List.replicate (i/9) 2)
  for i in List.range 27 do
    for j in List.range 27 do
      for k in [0,1] do
        IO.println (Occupancy.Posterior.test [i,j] pop (fun x => k*x%2))
"""
    ref=[]
    for i,j,k in product(range(27),range(27),range(2)):
        xs=[[v//(3**x)%3 for x in range(3)] for v in [i,j]]
        ratios={}
        ok=True
        for x in range(3):
            a,b=xs[0][x],xs[1][x]
            if a+b:
                p=Fraction(a,a+b)
                ok &= ratios.setdefault(k*x%2,p)==p
        ref.append(ok)
    assert execute(src,where,build)==[str(v).lower() for v in ref]
    print("likelihood comparisons",len(ref),"yes",sum(ref))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="likelihood-") as folder:
        run(Path(folder))
