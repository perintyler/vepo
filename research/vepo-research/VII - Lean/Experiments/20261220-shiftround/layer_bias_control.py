"""Verify interval sharpness and negative shifts."""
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
        compile_unit("LayerBias")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



OPEN="""
open EndTrim.Layers
"""

def run(where,build=True):
    src="import LayerBias"+OPEN+"""
#eval do
  for w in [1,2,3,5,8,11] do
    for lo in ([-11,-1,0,4] : List Int) do
      IO.println ((List.range 201).map fun n =>
        EndTrim.Layers.read w 5 (-lo) (Int.ofNat n-100))
"""
    got=iter(execute(src,where,build))
    tested=tie=0
    for w,lo in product([1,2,3,5,8,11],[-11,-1,0,4]):
        v=json.loads(next(got))
        assert v==[((n-lo)//w)%5 for n in range(-100,101)]
        for m,c,e in product(range(5),range(-1,1),range(lo,lo+w)):
            assert v[100+(m+5*c)*w+e]==m
            tested+=1
        assert v[100+lo+w]==1
        tie+=1
    assert next(got,None) is None
    print(tested,"valid decodings,",tie,"collisions at width equal to spacing")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="layer-bias-") as folder:
        run(Path(folder))
