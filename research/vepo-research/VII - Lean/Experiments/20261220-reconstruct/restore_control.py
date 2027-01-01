"""Brute force exact on-key uniform decoders for a single merged pair."""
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
        compile_unit("RestoreLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import RestoreLaw
open Occupancy.Posterior.Restore
#eval do
  let pop := fun i : Nat => (List.replicate (i%3) 0)++(List.replicate (i/3) 1)
  for i in List.range 9 do
    for j in List.range 9 do
      for d in [1,2,3,4,5] do
        let l := [i,j]
        let ok := fun r : List Nat => l.all (fun s =>
          let xs : List Nat := pop s
          decide (((xs.flatMap (fun _ => r)).count 0)=d*xs.count 0))
        IO.println ((List.range (d+1)).any (fun a =>
          ok ((List.replicate a 0)++(List.replicate (d-a) 1))))
"""
    expected=[]
    for i,j,d in product(range(9),range(9),range(1,6)):
        def works(r):
            return all((k%3+k//3)*r.count(x)==d*c for k in (i,j)
                       for x,c in enumerate([k%3,k//3]))
        expected.append(any(works(r) for r in product([0,1],repeat=d)))
    assert execute(src,where,build)==[str(x).lower() for x in expected]
    print("on-key controls",len(expected),"yes",sum(expected))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="restore-") as folder:
        run(Path(folder))
