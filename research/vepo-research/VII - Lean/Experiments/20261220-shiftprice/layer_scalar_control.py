"""Check the asymmetric bias at the edge of the error budget."""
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
        compile_unit("LayerRule")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



OPEN="""
open EndTrim.Layers
"""

def run(where,build=True):
    src="import LayerRule"+OPEN+"""
#eval do
  for n in List.range 2 do
    for j in List.range 8 do
      for c in List.range (8-j) do
        IO.println ((List.range 161).map fun i =>
          EndTrim.Layers.select n 8 5 (Int.ofNat j) (Int.ofNat c) (Int.ofNat i-80))
"""
    got=iter(execute(src,where,build))
    tested=wrong=0
    for n in range(2):
        for j in range(8):
            for c in range(8-j):
                values=json.loads(next(got))
                for m,a,h,r,e in product(range(5),[-1,0,1],range(8-j-c),range(j+1),range(c+1)):
                    u=(-1)**n*((m+a*5)*8+h-r)-e
                    assert values[u+80]==m
                    wrong+=(((-1)**n*u+4)//8)%5!=m
                    tested+=1
    assert next(got,None) is None and wrong
    print(tested,"valid residual combinations,",wrong,"failures with fixed half bias")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="layer-scalar-") as folder:
        run(Path(folder))
