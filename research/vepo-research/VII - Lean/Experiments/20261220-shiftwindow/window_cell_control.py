"""Check exact coordinates of all common free bits."""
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
        compile_unit("WindowSlots")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache




def run(where,build=True):
    src="""import WindowSlots
open EndTrim EndTrim.Layers EndTrim.Layers.Graph EndTrim.Layers.Window
def middle (p k : Nat) := (List.range p).map (Nat.testBit k)
def digitsOf (w : Word) := w.map Bool.toNat
#eval do
  for p in List.range 8 do
    for k in List.range (2^p) do
      for q in List.range 6 do
        IO.println (slots (shared (middle p k) q [q/2]))
"""
    got=iter(execute(src,where,build))
    cases=clipped=live=0
    for p in range(8):
        for k,q in product(range(2**p),range(6)):
            expected=[4*q+2*x+1 for x in range(p-q)
                      if all(k>>(x+i)&1 for i in [0,q//2,q])]
            gotrow=json.loads(next(got))
            assert sorted(gotrow)==expected
            cases+=1
            clipped+=p<q
            live+=bool(expected)
    assert clipped and live
    print(cases,"coordinate lists,",clipped,"short middles,",live,"nonempty")
    assert next(got,None) is None

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="window-2-") as folder:
        run(Path(folder))
