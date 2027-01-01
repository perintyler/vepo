"""Test exactness at each order including repeated positions."""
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
        compile_unit("WindowSharp")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import WindowSharp
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Window
def band (xs : List Nat) (j : Nat) : Int :=
  ↑(((picks j xs).map fun s => ((List.range 2).filter fun x =>
    s.all fun m => Nat.testBit m x).length).sum : Nat)
#eval do
  for t in List.range 256 do
    let xs := [t%4,t/4%4,t/16%4,t/64]
    IO.println ((List.range 6).map fun k => alternating (band xs) k)
"""
    got=iter(execute(src,where,build))
    cases=exact=gaps=0
    for t in range(256):
        xs=[t>>(2*i)&3 for i in range(4)]
        arities=[sum(x>>i&1 for x in xs) for i in range(2)]
        for k,v in enumerate(json.loads(next(got))):
            equal=v==(-1)**k*arities.count(0)
            assert equal==(max(arities)<=k)
            cases+=1
            exact+=equal
            gaps+=k==2 and not equal
    assert gaps
    print(cases,"orders,",exact,"equalities,",gaps,"triple obstructions at order two")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="window-4-") as folder:
        run(Path(folder))
