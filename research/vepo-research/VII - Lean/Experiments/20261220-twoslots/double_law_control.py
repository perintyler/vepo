"""Check two-seed feasibility by equality of columns and class sizes."""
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
        compile_unit("DoubleLaw")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    src="""import DoubleLaw
open Occupancy.Posterior Occupancy.Posterior.Combined Occupancy.Posterior.Restore
#eval do
  let rows := [[],[0],[0,1],[0,1,2],[0,0,1,2],[1,1,2,2],[2,1,0]]
  for a in rows do
    for b in rows do
      for k in [0,1] do
        for u in [0,1,2] do
          for v in [0,1,2] do
            for w in [0,1,2] do
              let f := fun x : Nat => [u,v,w][x]?.getD 0
              IO.println (compares [a,b] id f (fun x => x*k%2) && feasible [a,b] id f 2)
"""
    rows=[[],[0],[0,1],[0,1,2],[0,0,1,2],[1,1,2,2],[2,1,0]]
    expected=[]
    for a,b,k in product(rows,rows,range(2)):
        us=set(a+b)
        for f in product(range(3),repeat=3):
            ok=True
            for z in set(f):
                s=[x for x in us if f[x]==z]
                ok &= len(s)<=2 and len({(x*k%2,a.count(x),b.count(x)) for x in s})<=1
            expected.append(str(ok).lower())
    assert execute(src,where,build)==expected
    print(len(expected),"key comparisons",expected.count("true"),"eligible")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="double-law-") as folder:
        run(Path(folder))
