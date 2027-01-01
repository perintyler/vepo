"""Exhaust signed ternary-valued tables on two free bits and a triangle control."""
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
        compile_unit("AdaptiveSupport")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache


from adaptive_spectrum_control import optima

def run(where,build=True):
    src="""import AdaptiveSupport
open CutModel
#eval do
  for w in [(-1:Int),0,1] do
    for x in [(-1:Int),0,1] do
      for y in [(-1:Int),0,1] do
        for z in [(-1:Int),0,1] do
          let d : File := ⟨7,12,fun a b => if a then (if b then z else x) else (if b then y else w)⟩
          IO.println (prepare [d]).isSome
"""
    got=iter(execute(src,where,build))
    for t in product([-1,0,1],repeat=4):
        assert next(got)=="true" and optima(t)==(0,0)
    assert next(got,None) is None
    tri=[x.bit_count()*(x.bit_count()-1)//2 for x in range(8)]
    assert optima(tri)==(1,1)
    print("81 two-bit tables accepted, positive triangle needs one pin")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="adaptive-support-") as folder:
        run(Path(folder))
