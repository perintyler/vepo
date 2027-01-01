"""Exercise unary realizations with signed slopes, empty and repeated indices."""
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
        compile_unit("UnaryBuild")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





def run(where,build=True):
    src="""import UnaryBuild
open CutModel CutModel.Alignment CutModel.Alignment.Residual CutModel.Alignment.Residual.Unary
#eval do
  for u in ([-3,0,2] : List Int) do
    for i in ([-1,0,2] : List Int) do
      for j in ([-2,0,1] : List Int) do
        let d := fun n : Nat => if n=0 then i else j
        for vs in ([[],[0],[0,1],[1,0,1]] : List (List Nat)) do
          let ss := start u::List.map (block d) vs
          let t := Alternating.runA ((-u).toNat+floorLen d vs)
          for n in List.range 4 do
            let w := render ss (fun a => Nat.testBit n a)
            IO.println [w.length,t.length,w.length+t.length-2*fast w t]
"""
    expected=[]
    for u,i,j in product([-3,0,2],[-1,0,2],[-2,0,1]):
        for vs in [[],[0],[0,1],[1,0,1]]:
            t=max(-u,0)+sum(max(-(i,j)[a],0) for a in vs)
            for n in range(4):
                p=u+sum((i,j)[a] for a in vs if n>>a&1)
                expected.append([t+p,t,abs(p)])
    assert list(map(json.loads,execute(src,where,build)))==expected
    print(len(expected),"signed unary realization checks")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="unary-tests-") as folder:
        run(Path(folder))
