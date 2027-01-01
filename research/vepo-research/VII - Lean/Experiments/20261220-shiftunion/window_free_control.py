"""Check common window dimension by union of translated marker sets."""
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
        compile_unit("WindowFree")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import WindowFree
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Window
def middle (p k : Nat) := (List.range p).map (Nat.testBit k)
def digitsOf (w : Word) := w.map Bool.toNat
#eval do
  for p in List.range 7 do
    for k in List.range (2^p) do
      for q in List.range 5 do
        IO.println ((List.range (2^(q-1))).map fun b =>
          let xs := (shifts q).filter fun i => Nat.testBit b (i-1)
          (shared (middle p k) q xs).count true)
"""
    got=iter(execute(src,where,build))
    cases=off=0
    for p in range(7):
        for k,q in product(range(2**p),range(5)):
            markers={i for i in range(p) if not k>>i&1}
            row=[]
            for b in range(1<<max(0,q-1)):
                shifts={0,q,*(i for i in range(1,q) if b>>(i-1)&1)}
                covered={x-i for x in markers for i in shifts}
                actual=len(set(range(p-q))-covered)
                off+=actual!=max(0,p-q)-len(covered)
                row.append(actual)
                cases+=1
            assert json.loads(next(got))==row
    assert off
    print(cases,"dimensions,",off,"failures without clipping")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="window-3-") as folder:
        run(Path(folder))
