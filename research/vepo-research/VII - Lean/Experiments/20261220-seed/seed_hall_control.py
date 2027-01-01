"""Exhaustive uniform three-seed tables versus the Hall checker."""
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
        compile_unit("SeedCheck")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import SeedCheck
open Occupancy.Hall.Seed
#eval do
  for r in List.range 64 do
    IO.println (check [0,1,2] (fun i => [0,1].filter (fun x => r.testBit (2*i+x))) 2 3)
"""
    expected=[]
    for r in range(64):
        obs=[[x for x in range(2) if (r>>(2*i+x))&1] for i in range(3)]
        def ok(l):
            return all(sum(l[3*x+z]==i for x in row for z in range(3))>=2*len(row)
                       for i,row in enumerate(obs))
        expected.append(any(ok(l) for l in product(range(3),repeat=6)))
    assert execute(src,where,build)==[str(t).lower() for t in expected]
    print("uniform seed experiments",len(expected),"yes",sum(expected))

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="seed-") as folder:
        run(Path(folder))
