"""Check the triple criterion with two general solvers."""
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
        compile_unit("DoubleBest")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import DoubleBest
open Occupancy.Posterior.Combined
#eval do
  let rows := [[],[0],[0,1],[0,1,2],[0,0,1,2],[1,1,2,2],[2,1,0]]
  for a in rows do
    for b in rows do
      for k in [0,1] do
        let c := fun x : Nat => x*k%2
        IO.println (Double.check [a,b] id c)
        IO.println (testKey [a,b] id c 2)
        IO.println (chooseKey [a,b] id c 2).isSome
"""
    rows=[[],[0],[0,1],[0,1,2],[0,0,1,2],[1,1,2,2],[2,1,0]]
    expected=[]
    for a,b,k in product(rows,rows,range(2)):
        sig=[(x*k%2,a.count(x),b.count(x)) for x in set(a+b)]
        expected.extend([str(all(sig.count(t)<=2 for t in sig)).lower()]*3)
    assert execute(src,where,build)==expected
    print(len(expected)//3,"three-way comparisons",expected.count("false")//3,"without coarsest key")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="double-top-") as folder:
        run(Path(folder))
